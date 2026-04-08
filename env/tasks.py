
import random

BASE_NOISE = [
    "User accessed dashboard",
    "Routine backup completed",
    "Scheduled scan finished",
    "Heartbeat signal OK",
    "Admin login from internal IP",
    "Cache warmup task executed"
]

FALSE_POSITIVES = [
    "Suspicious login from internal IP (false alarm)",
    "CPU spike due to scheduled job",
    "Backup access by admin (legitimate)",
    "Unusual traffic from monitoring agent (expected)",
]

ATTACK_LIBRARY = {
    "phishing": {
        "stages": [
            ["User clicked suspicious email link", "New device login recorded"],
            ["Login from unknown IP 185.23.44.1", "Multiple failed logins"],
            ["Credential misuse detected", "Privileged action attempted"]
        ],
        "solution": ["reset_credentials", "block_ip"]
    },
    "malware": {
        "stages": [
            ["Unknown executable launched on host-2", "Unsigned binary executed"],
            ["High CPU usage + outbound traffic spike", "Beaconing to C2 suspected"],
            ["Persistence registry key added", "Lateral movement attempt detected"]
        ],
        "solution": ["isolate_system", "scan_system"]
    },
    "ransomware": {
        "stages": [
            ["Suspicious SMB traffic detected", "Shadow copies deleted"],
            ["Multiple systems encrypting files", "File extensions changing rapidly"],
            ["Backup server accessed unexpectedly", "Ransom note dropped"]
        ],
        "solution": ["isolate_system", "restore_backup"]
    }
}

def multi_attack():
    # combine two attacks for difficulty
    a, b = random.sample(list(ATTACK_LIBRARY.keys()), 2)
    a_task = ATTACK_LIBRARY[a]
    b_task = ATTACK_LIBRARY[b]

    stages = []
    for i in range(3):
        merged = a_task["stages"][i] + b_task["stages"][i]
        stages.append(merged)

    solution = list(dict.fromkeys(a_task["solution"] + b_task["solution"]))

    return {
        "name": f"{a}+{b}",
        "stages": stages,
        "solution": solution
    }

def get_task():
    return multi_attack()
