
from fastapi import FastAPI
from env.environment import CyberSecEnv
from env.models import Action

app = FastAPI()
env = CyberSecEnv()

@app.post("/reset")
async def reset():
    obs = await env.reset()
    return obs.dict()

@app.post("/step")
async def step(action: Action):
    obs, reward, done, info = await env.step(action)
    return {"observation": obs.dict(), "reward": reward, "done": done, "info": info}
