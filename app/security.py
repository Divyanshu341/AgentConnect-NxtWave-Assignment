import hashlib,secrets
from fastapi import Header,HTTPException,Depends
from sqlalchemy.orm import Session
from .database import get_db
from .models import Agent
def new_api_key(): return "agc_"+secrets.token_urlsafe(32)
def hash_key(key): return hashlib.sha256(key.encode()).hexdigest()
def get_current_agent(x_agent_key:str=Header(...,alias="X-Agent-Key"),db:Session=Depends(get_db)):
    agent=db.query(Agent).filter(Agent.api_key_hash==hash_key(x_agent_key)).first()
    if not agent: raise HTTPException(401,"Invalid or missing agent API key")
    return agent
