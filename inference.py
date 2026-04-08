
import asyncio
import os
from typing import List
from openai import OpenAI
from env.environment import CyberSecEnv
from env.models import Action

API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
HF_TOKEN = os.getenv("HF_TOKEN")

MAX_STEPS = 10

def log_start(task, env, model):
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step, action, reward, done, error):
    print(f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error={error}", flush=True)

def log_end(success, steps, score, rewards):
    rs = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rs}", flush=True)

PLANNER_PROMPT = """You are a cybersecurity incident planner.
Analyze logs, infer attack types, and propose the BEST next action from allowed_actions.
Return ONLY one action."""

EXECUTOR_PROMPT = """You are an execution agent.
Given a planned action, verify it against logs and choose the safest high-impact action.
Return ONLY one action."""

def planner(client, obs, memory):
    msg = f"Logs:{obs.logs}\nStage:{obs.stage}\nMemory:{memory}"
    try:
        r = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role":"system","content":PLANNER_PROMPT},{"role":"user","content":msg}],
            temperature=0.2
        )
        return r.choices[0].message.content.strip()
    except:
        return "analyze_logs"

def executor(client, obs, plan):
    msg = f"Plan:{plan}\nLogs:{obs.logs}"
    try:
        r = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role":"system","content":EXECUTOR_PROMPT},{"role":"user","content":msg}],
            temperature=0.1
        )
        return r.choices[0].message.content.strip()
    except:
        return plan

async def main():
    client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)
    env = CyberSecEnv()

    obs = await env.reset()
    rewards: List[float] = []
    memory = []

    log_start("multi_attack","cybersecops_elite",MODEL_NAME)

    for step in range(1, MAX_STEPS+1):
        plan = planner(client, obs, memory)
        action_str = executor(client, obs, plan)

        action = Action(action_type=action_str)
        obs, reward, done, info = await env.step(action)

        rewards.append(reward)
        memory.append(action_str)

        log_step(step, action_str, reward, done, "null")

        if done:
            break

    score = info.get("score", sum(rewards)/len(rewards))
    score = max(0.0, min(score, 1.0))
    success = score > 0.3

    log_end(success, step, score, rewards)

    await env.close()

if __name__ == "__main__":
    asyncio.run(main())
