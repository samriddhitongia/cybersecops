
import random
from .models import Observation
from .tasks import get_task, BASE_NOISE, FALSE_POSITIVES
from .graders import grade

class CyberSecEnv:
    def __init__(self):
        self.task = None
        self.actions = []
        self.stage = 0
        self.steps = 0
        self.max_steps = 10
        self.secondary_trigger = False

    def allowed_actions(self):
        return [
            "analyze_logs","block_ip","isolate_system",
            "reset_credentials","restore_backup","scan_system","ignore"
        ]

    async def reset(self):
        random.seed(42)
        self.task = get_task()
        self.actions = []
        self.stage = 0
        self.steps = 0
        self.secondary_trigger = False
        return self._obs()

    def _make_logs(self):
        base = self.task["stages"][self.stage]
        noise = random.sample(BASE_NOISE, k=min(2, len(BASE_NOISE)))
        fp = random.sample(FALSE_POSITIVES, k=1)
        return base + noise + fp

    def _obs(self):
        return Observation(
            logs=self._make_logs(),
            alerts=["Anomaly detected"] if self.stage > 0 else [],
            anomalies=["traffic spike"] if self.stage >= 1 else [],
            system_status="critical" if self.stage == 2 else "degraded",
            stage=self.stage,
            allowed_actions=self.allowed_actions()
        )

    async def step(self, action):
        if action.action_type not in self.allowed_actions():
            return self._obs(), -0.3, True, {}

        self.steps += 1
        self.actions.append(action.action_type)

        reward = 0.0
        if action.action_type in self.task["solution"]:
            reward += 0.3
        else:
            reward -= 0.2

        if action.action_type == "ignore":
            reward -= 0.3

        if self.actions.count(action.action_type) > 1:
            reward -= 0.1

        reward -= 0.05 * self.stage

        # evolving condition
        if self.stage == 2 and not self.secondary_trigger:
            self.secondary_trigger = True
            if "scan_system" not in self.task["solution"]:
                self.task["solution"].append("scan_system")

        done = False
        if set(self.task["solution"]).issubset(set(self.actions)):
            reward += 0.5
            done = True

        if self.steps >= self.max_steps:
            done = True

        # escalate stage
        if not done and self.stage < 2:
            self.stage += 1

        obs = self._obs()
        info = {}
        if done:
            info["score"] = grade(self.actions, self.task["solution"], self.steps, self.stage)

        return obs, float(reward), bool(done), info

    async def state(self):
        return {"stage": self.stage, "actions": self.actions}

    async def close(self):
        pass
