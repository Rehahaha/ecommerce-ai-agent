import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "logs" / "interactions.jsonl"


def log_event(channel, action, query, result, session_id=""):
    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "channel": channel,
        "action": action,
        "query": query,
        "result": result,
        "session_id": session_id,
    }
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
