import json


def build_response(cmd, args, result, req_id=None):
    status = "ok"
    if isinstance(result, str):
        low = result.lower()
        if (
            low.startswith("error")
            or low.startswith("invalid")
            or "not supported" in low
            or "no active session" in low
            or low.startswith("unknown command")
            or low.startswith("command error")
        ):
            status = "error"
    payload = {"status": status, "command": cmd, "args": args or {}}
    if req_id is not None:
        payload["id"] = req_id
    if status == "ok":
        payload["result"] = result
    else:
        payload["error"] = result
    return (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")


def translate_json_command(cmd, args):
    """Map structured commands + args to legacy string commands when possible.
    Returns a string or None if not mappable.
    """
    args = args or {}

    if cmd == "set_volume":
        percent = args.get("percent")
        if percent is None:
            return None
        return f"set_volume_{percent}"

    if cmd == "set_app_volume":
        app = args.get("app") or args.get("app_name")
        percent = args.get("percent")
        if not app or percent is None:
            return None
        return f"set_app_volume__{app}_{percent}".replace("__", "_")

    if cmd == "set_master_mute":
        mute = args.get("mute")
        if mute is None:
            return None
        flag = 1 if bool(mute) else 0
        return f"set_master_mute_{flag}"

    if cmd == "set_app_mute":
        app = args.get("app") or args.get("app_name")
        mute = args.get("mute")
        if not app or mute is None:
            return None
        flag = 1 if bool(mute) else 0
        return f"set_app_mute__{app}_{flag}".replace("__", "_")

    if cmd == "open":
        target = args.get("target")
        if not target:
            return None
        return f"open_{str(target).lower()}"

    if cmd in (
        "media_play_pause",
        "media_skip_forward_10",
        "media_rewind_10",
        "media_rewind_30",
        "media_skip_forward_30",
        "media_next_episode",
    ):
        return cmd

    return None

