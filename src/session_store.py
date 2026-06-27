import json
import uuid
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SESSIONS_DIR = BASE_DIR / "sessions"


def create_session_id():
    return uuid.uuid4().hex[:12]


def get_session_file(session_id):
    return SESSIONS_DIR / f"{session_id}.json"


def load_session(session_id):
    file_path = get_session_file(session_id)
    if not file_path.exists():
        return []
    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def append_session_message(session_id, role, content):
    messages = load_session(session_id)
    messages.append(
        {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }
    )
    with get_session_file(session_id).open("w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)
    return messages
