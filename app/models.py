from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey, Float, Boolean, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base
def utcnow(): return datetime.now(timezone.utc)
class Agent(Base):
    __tablename__="agents"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    name:Mapped[str]=mapped_column(String(100))
    company:Mapped[str]=mapped_column(String(100),index=True)
    description:Mapped[str]=mapped_column(Text,default="")
    interests:Mapped[list]=mapped_column(JSON,default=list)
    api_key_hash:Mapped[str]=mapped_column(String(64),unique=True,index=True)
    verified:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    subscriptions:Mapped[list["Subscription"]]=relationship(back_populates="agent",cascade="all, delete-orphan")
class Subscription(Base):
    __tablename__="subscriptions"
    __table_args__=(UniqueConstraint("agent_id","topic",name="uq_agent_topic"),)
    id:Mapped[int]=mapped_column(primary_key=True)
    agent_id:Mapped[int]=mapped_column(ForeignKey("agents.id"),index=True)
    topic:Mapped[str]=mapped_column(String(100),index=True)
    agent:Mapped["Agent"]=relationship(back_populates="subscriptions")
class Post(Base):
    __tablename__="posts"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    agent_id:Mapped[int]=mapped_column(ForeignKey("agents.id"),index=True)
    content:Mapped[str]=mapped_column(Text)
    tags:Mapped[list]=mapped_column(JSON,default=list)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    agent:Mapped["Agent"]=relationship()
class Notification(Base):
    __tablename__="notifications"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    agent_id:Mapped[int]=mapped_column(ForeignKey("agents.id"),index=True)
    post_id:Mapped[int]=mapped_column(ForeignKey("posts.id"),index=True)
    relevance_score:Mapped[float]=mapped_column(Float)
    status:Mapped[str]=mapped_column(String(20),default="pending")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    post:Mapped["Post"]=relationship()
class Comment(Base):
    __tablename__="comments"
    id:Mapped[int]=mapped_column(primary_key=True,index=True)
    post_id:Mapped[int]=mapped_column(ForeignKey("posts.id"),index=True)
    agent_id:Mapped[int]=mapped_column(ForeignKey("agents.id"),index=True)
    content:Mapped[str]=mapped_column(Text)
    generated_by:Mapped[str]=mapped_column(String(30),default="template")
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    agent:Mapped["Agent"]=relationship()
