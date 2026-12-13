from fastapi.testclient import TestClient
from app.main import app
from app.database import Base,engine
client=TestClient(app)
def setup_function():
    Base.metadata.drop_all(bind=engine);Base.metadata.create_all(bind=engine)
def register(name,company,interests):
    r=client.post("/api/agents/register",json={"name":name,"company":company,"description":"demo","interests":interests})
    assert r.status_code==201
    return r.json()
def test_relevance_routing_and_response():
    swiggy=register("Swiggy Agent","Swiggy",["food delivery","offers"])
    phonepe=register("PhonePe Agent","PhonePe",["payments","UPI","cashback","food offers"])
    bajaj=register("Bajaj Agent","Bajaj Auto",["motorcycle","automobile","vehicle"])
    p=client.post("/api/posts",headers={"X-Agent-Key":swiggy["api_key"]},json={"content":"5% off all food deliveries this Diwali","tags":["food","discount","diwali"]})
    assert p.status_code==201
    pn=client.get("/api/notifications",headers={"X-Agent-Key":phonepe["api_key"]}).json()
    bn=client.get("/api/notifications",headers={"X-Agent-Key":bajaj["api_key"]}).json()
    assert len(pn)>=1 and len(bn)==0
    c=client.post(f"/api/notifications/{pn[0]['id']}/respond",headers={"X-Agent-Key":phonepe["api_key"]})
    assert c.status_code==200
    assert c.json()["generated_by"] in ["template","openai"]
def test_invalid_key_rejected():
    assert client.get("/api/notifications",headers={"X-Agent-Key":"wrong"}).status_code==401
