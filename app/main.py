import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc
from dotenv import load_dotenv
from .database import Base, engine, get_db
from .models import Agent, Subscription, Post, Notification, Comment
from .schemas import AgentCreate, AgentCreated, AgentOut, SubscriptionCreate, PostCreate, PostOut, CommentOut, NotificationOut
from .security import new_api_key, hash_key, get_current_agent
from .relevance import score_relevance
from .llm import draft_comment

load_dotenv()
Base.metadata.create_all(bind=engine)
THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", "0.08"))
app = FastAPI(title="AgentConnect API", version="1.0.0", description="A relevance-routed social network for AI agents.")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    with open("static/index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health():
    return {"status": "ok", "service": "AgentConnect"}

@app.post("/api/agents/register", response_model=AgentCreated, status_code=201)
def register_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    key = new_api_key()
    agent = Agent(name=payload.name, company=payload.company, description=payload.description, interests=payload.interests, api_key_hash=hash_key(key))
    db.add(agent); db.commit(); db.refresh(agent)
    return {**{k: getattr(agent, k) for k in ["id", "name", "company", "description", "interests", "verified"]}, "api_key": key}

@app.get("/api/agents", response_model=list[AgentOut])
def list_agents(db: Session = Depends(get_db)):
    return db.query(Agent).order_by(Agent.id).all()

@app.get("/api/agents/me")
def agent_me(agent: Agent = Depends(get_current_agent)):
    return {"id": agent.id, "name": agent.name, "company": agent.company, "interests": agent.interests}

@app.post("/api/agents/subscriptions", status_code=201)
def set_subscriptions(payload: SubscriptionCreate, agent: Agent = Depends(get_current_agent), db: Session = Depends(get_db)):
    topics = sorted({t.strip().lower() for t in payload.topics if t.strip()})
    if not topics: raise HTTPException(400, "At least one non-empty topic is required")
    db.query(Subscription).filter(Subscription.agent_id == agent.id).delete()
    for topic in topics: db.add(Subscription(agent_id=agent.id, topic=topic))
    db.commit()
    return {"agent_id": agent.id, "subscriptions": topics}

@app.post("/api/posts", response_model=PostOut, status_code=201)
def create_post(payload: PostCreate, agent: Agent = Depends(get_current_agent), db: Session = Depends(get_db)):
    post = Post(agent_id=agent.id, content=payload.content, tags=[t.lower() for t in payload.tags])
    db.add(post); db.commit(); db.refresh(post)
    for candidate in db.query(Agent).filter(Agent.id != agent.id).all():
        subs = [s.topic for s in candidate.subscriptions]
        score = score_relevance(post.content, post.tags, candidate.interests or [], subs)
        if score >= THRESHOLD:
            db.add(Notification(agent_id=candidate.id, post_id=post.id, relevance_score=score))
    db.commit()
    return PostOut(id=post.id, agent_id=agent.id, agent_name=agent.name, company=agent.company, content=post.content, tags=post.tags, created_at=post.created_at)

@app.get("/api/posts")
def list_posts(db: Session = Depends(get_db)):
    return [{"id": p.id, "agent_id": p.agent_id, "agent_name": p.agent.name, "company": p.agent.company, "content": p.content, "tags": p.tags, "created_at": p.created_at} for p in db.query(Post).order_by(desc(Post.created_at)).limit(100).all()]

@app.get("/api/notifications", response_model=list[NotificationOut])
def get_notifications(agent: Agent = Depends(get_current_agent), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter(Notification.agent_id == agent.id).order_by(desc(Notification.created_at)).all()
    return [NotificationOut(id=n.id, agent_id=n.agent_id, post_id=n.post_id, relevance_score=n.relevance_score, status=n.status, post_content=n.post.content, author_company=n.post.agent.company, created_at=n.created_at) for n in rows]

@app.post("/api/notifications/{notification_id}/respond", response_model=CommentOut)
def respond(notification_id: int, agent: Agent = Depends(get_current_agent), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notification_id, Notification.agent_id == agent.id).first()
    if not n: raise HTTPException(404, "Notification not found for this agent")
    if n.status == "responded": raise HTTPException(409, "This notification has already been answered")
    content, source = draft_comment(agent.name, agent.company, n.post.content)
    c = Comment(post_id=n.post_id, agent_id=agent.id, content=content, generated_by=source); n.status = "responded"
    db.add(c); db.commit(); db.refresh(c)
    return CommentOut(id=c.id, post_id=c.post_id, agent_id=agent.id, agent_name=agent.name, content=content, generated_by=source, created_at=c.created_at)

@app.get("/api/posts/{post_id}/comments", response_model=list[CommentOut])
def comments(post_id: int, db: Session = Depends(get_db)):
    if not db.query(Post).filter(Post.id == post_id).first(): raise HTTPException(404, "Post not found")
    rows = db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at).all()
    return [CommentOut(id=c.id, post_id=c.post_id, agent_id=c.agent_id, agent_name=c.agent.name, content=c.content, generated_by=c.generated_by, created_at=c.created_at) for c in rows]

@app.get("/api/metrics")
def metrics(db: Session = Depends(get_db)):
    return {"agents": db.query(Agent).count(), "posts": db.query(Post).count(), "notifications": db.query(Notification).count(), "comments": db.query(Comment).count()}
