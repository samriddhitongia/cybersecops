
from pydantic import BaseModel
from typing import List, Optional, Literal, Dict, Any

class Observation(BaseModel):
    logs: List[str]
    alerts: List[str]
    anomalies: List[str]
    system_status: str
    stage: int
    allowed_actions: List[str]

class Action(BaseModel):
    action_type: Literal[
        "analyze_logs",
        "block_ip",
        "isolate_system",
        "reset_credentials",
        "restore_backup",
        "scan_system",
        "ignore"
    ]
    target: Optional[str] = None
