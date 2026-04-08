
import asyncio
import os
from typing import List
from openai import OpenAI
from env.environment import CyberEnv
from env.models import Action

API_BASE_URL = os.getenv("API_BASE_URL")
API_KEY = os.getenv("HF_TOKEN")
MODEL_NAME = os.getenv("MODEL_NAME")

MAX_STEPS = 5
SUCCESS_SCORE_THRESHOLD = 0.3
MAX_TOTAL_REWARD = 5

def log_start(task, env, model):
    print(f"[START] task={task} env={env} model={model}")

def log_step(step, action, reward, done, error):
    print(f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error=null")

def log_end(success, steps, score, rewards):
    r = ",".join([str(x) for x in rewards])
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={r}")

def get_model_message(client, logs):
    try:
        res = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role":"user","content":str(logs)}]
        )
        return res.choices[0].message.content.strip()
    except:
        return "block_ip"

async def main():
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    env = CyberEnv()

    history: List[str] = []
    rewards: List[float] = []
    steps_taken = 0

    log_start("cyber", "env", MODEL_NAME)

    result = await env.reset()

    for step in range(1, MAX_STEPS+1):
        message = get_model_message(client, result.observation.logs)

        result = await env.step(Action(message=message))

        reward = result.reward
        done = result.done

        rewards.append(reward)
        steps_taken = step

        log_step(step, message, reward, done, None)

        if done:
            break

    score = sum(rewards)/MAX_TOTAL_REWARD
    success = score > SUCCESS_SCORE_THRESHOLD

    await env.close()
    log_end(success, steps_taken, score, rewards)

if __name__ == "__main__":
    asyncio.run(main())
