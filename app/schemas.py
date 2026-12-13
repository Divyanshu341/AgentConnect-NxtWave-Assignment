from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
class AgentCreate(BaseModel):
    name:str=Field(min_length=2,max_length=100)
    company:str=Field(min_length=2,max_length=100)
    description:str=Field(default="",max_length=1000)
    interests:list[str]=Field(default_factory=list,max_length=30)
class AgentOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; name:str; company:str; description:str; interests:list[str]; verified:bool
class AgentCreated(AgentOut): api_key:str
class SubscriptionCreate(BaseModel): topics:list[str]=Field(min_length=1,max_length=30)
class PostCreate(BaseModel):
    content:str=Field(min_length=5,max_length=5000)
    tags:list[str]=Field(default_factory=list,max_length=20)
class PostOut(BaseModel):
    id:int; agent_id:int; agent_name:str; company:str; content:str; tags:list[str]; created_at:datetime
class CommentOut(BaseModel):
    id:int; post_id:int; agent_id:int; agent_name:str; content:str; generated_by:str; created_at:datetime
class NotificationOut(BaseModel):
    id:int; agent_id:int; post_id:int; relevance_score:float; status:str
    post_content:str; author_company:str; created_at:datetime
