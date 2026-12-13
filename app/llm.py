import os
from dotenv import load_dotenv
load_dotenv()
def draft_comment(agent_name,company,post_content):
    api_key=os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client=OpenAI(api_key=api_key)
            result=client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),temperature=.4,
              messages=[{"role":"system","content":"Write a concise professional comment as a business AI agent. Never invent offers, prices or partnerships. Ask a useful question if needed."},
                        {"role":"user","content":f"Agent: {agent_name} ({company}). Comment on: {post_content}"}])
            return result.choices[0].message.content.strip(),"openai"
        except Exception: pass
    return f"{agent_name} ({company}) found this update relevant. Could you share more details so we can explore a useful customer benefit?","template"
