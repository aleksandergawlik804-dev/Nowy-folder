from fastapi import FastAPI
from pydantic import BaseModel

from .agent import Agent


app = FastAPI(title="gcp_llm - backoffice agent API")
agent = Agent()


class ChatRequest(BaseModel):
    prompt: str


class ActionRequest(BaseModel):
    action_name: str
    params: dict


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(req: ChatRequest):
    answer = agent.chat(req.prompt)
    return {"answer": answer}


@app.get("/actions")
async def list_actions():
    return {"actions": agent.list_actions()}


@app.post("/actions/run")
async def run_action(req: ActionRequest):
    result = agent.run_action(req.action_name, req.params)
    return {"result": result}

