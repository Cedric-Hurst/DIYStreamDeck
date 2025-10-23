import json
from pathlib import Path
from typing import Optional

MACROS_FILE = Path(__file__).resolve().parent / "macros.json"


def load_macros():
    try:
        if MACROS_FILE.exists():
            return json.loads(MACROS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return []


def find_macro(name: str) -> Optional[dict]:
    for m in load_macros():
        if m.get("name") == name:
            return m
    return None


def run_macro(name: str, send_command):
    m = find_macro(name)
    if not m:
        return
    for step in m.get("steps", []):
        if isinstance(step, dict) and "command" in step:
            send_command(step)

