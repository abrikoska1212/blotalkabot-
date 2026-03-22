import os
from config import SAVES_DIR, MAX_RECENT_LINES


def _save_dir(user_id: int) -> str:
    path = os.path.join(SAVES_DIR, str(user_id))
    os.makedirs(path, exist_ok=True)
    return path


def _read(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write(path: str, content: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _append(path: str, line: str):
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ─── Public API ─────────────────────────────────────────────────────────────

def load_memory(user_id: int) -> dict:
    d = _save_dir(user_id)
    return {
        "summary": _read(os.path.join(d, "summary.txt")),
        "recent":  _read(os.path.join(d, "recent.txt")),
        "full":    _read(os.path.join(d, "story_full.txt")),
    }


def add_message(user_id: int, role: str, content: str):
    """role: PLAYER | NARRATOR"""
    d = _save_dir(user_id)
    line = f"[{role}]: {content}"

    _append(os.path.join(d, "story_full.txt"), line)
    _append(os.path.join(d, "recent.txt"), line)

    # trim recent.txt to MAX_RECENT_LINES
    recent_path = os.path.join(d, "recent.txt")
    lines = _read(recent_path).strip().splitlines()
    if len(lines) > MAX_RECENT_LINES:
        _write(recent_path, "\n".join(lines[-MAX_RECENT_LINES:]) + "\n")


def update_summary(user_id: int, text: str):
    d = _save_dir(user_id)
    _write(os.path.join(d, "summary.txt"), text)


def full_history(user_id: int) -> str:
    d = _save_dir(user_id)
    return _read(os.path.join(d, "story_full.txt"))
