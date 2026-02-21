from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="PyXA Server", version="1.0.0")

class CommandRequest(BaseModel):
    intent: str

@app.get("/status")
async def status():
    return {"status": "online", "version": "1.0.0", "core": "idle"}

@app.post("/command")
async def command(request: CommandRequest):
    return {"status": "accepted", "intent": request.intent}
