
from fastapi import FastAPI
from env.environment import CyberEnv

app = FastAPI()
env = CyberEnv()

@app.post("/reset")
async def reset():
    res = await env.reset()
    return res.observation.dict()
