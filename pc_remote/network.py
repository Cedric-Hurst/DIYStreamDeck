import socket
import time
import os
import json

try:
    # Load .env into environment if available
    from config import load_env  # type: ignore
    load_env()
except Exception:
    pass

SERVER_IP = os.getenv("SERVER_IP", "192.168.86.218")
PORT = int(os.getenv("PORT", "9999"))
PING_INTERVAL = int(os.getenv("PING_INTERVAL", "3"))


def _to_structured(cmd):
    """Translate legacy string commands to structured JSON-compatible objects.
    Returns dict with keys: command, args. Returns None if unmapped.
    """
    # Already structured
    if isinstance(cmd, dict) and "command" in cmd:
        return {"command": cmd.get("command"), "args": cmd.get("args") or {}}

    if not isinstance(cmd, str):
        return None

    if cmd.startswith("set_volume_"):
        try:
            percent = int(cmd.split("_", 2)[-1])
            return {"command": "set_volume", "args": {"percent": percent}}
        except Exception:
            return None

    if cmd.startswith("set_app_volume_"):
        try:
            tail = cmd.replace("set_app_volume_", "", 1)
            app, percent = tail.rsplit("_", 1)
            return {"command": "set_app_volume", "args": {"app": app, "percent": int(percent)}}
        except Exception:
            return None

    if cmd.startswith("set_master_mute_"):
        try:
            flag = cmd.split("_", 3)[-1]
            return {"command": "set_master_mute", "args": {"mute": bool(int(flag))}}
        except Exception:
            return None

    if cmd.startswith("set_app_mute_"):
        try:
            tail = cmd.replace("set_app_mute_", "", 1)
            app, flag = tail.rsplit("_", 1)
            return {"command": "set_app_mute", "args": {"app": app, "mute": bool(int(flag))}}
        except Exception:
            return None

    if cmd.startswith("open_"):
        target = cmd.replace("open_", "", 1)
        return {"command": "open", "args": {"target": target}}

    if cmd in (
        "media_play_pause",
        "media_skip_forward_10",
        "media_rewind_10",
        "media_rewind_30",
        "media_skip_forward_30",
        "media_next_episode",
    ):
        return {"command": cmd, "args": {}}

    return None


def _read_line(sock):
    """Read a single newline-terminated line from a connected socket."""
    chunks = []
    while True:
        data = sock.recv(4096)
        if not data:
            break
        chunks.append(data)
        joined = b"".join(chunks)
        if b"\n" in joined:
            line, _rest = joined.split(b"\n", 1)
            return line.decode("utf-8", errors="ignore")
    return b"".join(chunks).decode("utf-8", errors="ignore")


def send_command(command, result_label=None):
    """Send command to the server.
    - If a known legacy string, send as JSONL for structured response.
    - If an unmapped string, send as legacy text.
    - If a dict with 'command'/'args', send as JSONL directly.
    """
    try:
        structured = _to_structured(command)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            server_ip = os.getenv("SERVER_IP", SERVER_IP)
            port = int(os.getenv("PORT", str(PORT)))
            s.connect((server_ip, port))

            if structured is not None:
                payload = {"command": structured["command"], "args": structured.get("args", {})}
                line = json.dumps(payload, ensure_ascii=False) + "\n"
                s.sendall(line.encode("utf-8"))
                raw = _read_line(s)
                try:
                    resp_obj = json.loads(raw)
                    if resp_obj.get("status") == "ok":
                        text = str(resp_obj.get("result", "OK"))
                    else:
                        text = f"Error: {resp_obj.get('error', 'Unknown error')}"
                except Exception:
                    text = raw or ""
            else:
                s.sendall(str(command).encode("utf-8"))
                text = s.recv(4096).decode("utf-8", errors="ignore")

            if result_label is not None:
                try:
                    result_label.after(0, lambda: result_label.config(text=f">> {text}"))
                except Exception:
                    result_label.config(text=f">> {text}")
            return text

    except Exception as e:
        if result_label is not None:
            try:
                result_label.after(0, lambda: result_label.config(text=f"Error: {e}"))
            except Exception:
                result_label.config(text=f"Error: {e}")
        return None


def check_server_status(server_status_label):
    """Continuously ping the server and update a status label in a thread-safe way."""
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2)
                server_ip = os.getenv("SERVER_IP", SERVER_IP)
                port = int(os.getenv("PORT", str(PORT)))
                s.connect((server_ip, port))
                server_status_label.after(0, lambda: server_status_label.config(text="PC Online", foreground="green"))
        except Exception:
            server_status_label.after(0, lambda: server_status_label.config(text="PC Offline", foreground="red"))
        time.sleep(PING_INTERVAL)
