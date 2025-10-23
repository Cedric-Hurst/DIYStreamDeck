from . import audio, apps, media, input as inputh


def handle_legacy(command: str) -> str:
    # Order matters: try specific handlers
    for handler in (audio, apps, media):
        res = handler.try_handle(command)
        if res is not None:
            return res
    return "Unknown command"


def handle_structured(cmd: str, args: dict | None) -> str:
    # Direct structured commands first (input/misc)
    res = inputh.try_handle(cmd, args or {})
    if res is not None:
        return res
    # Fallback JSON commands can be added here if needed
    return "Unknown command"

