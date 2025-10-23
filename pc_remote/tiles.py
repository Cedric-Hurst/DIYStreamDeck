import json
from pathlib import Path
from typing import List, Dict

TILES_FILE = Path(__file__).resolve().parent / "tiles.json"


def load_tiles() -> List[Dict]:
    try:
        if TILES_FILE.exists():
            return json.loads(TILES_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return []


def save_tiles(tiles: List[Dict]) -> None:
    try:
        TILES_FILE.write_text(json.dumps(tiles, indent=2), encoding="utf-8")
    except Exception:
        pass


def add_tile(tile: Dict) -> None:
    tiles = load_tiles()
    tiles.append(tile)
    save_tiles(tiles)


def tiles_for_page(page_name: str) -> List[Dict]:
    page = str(page_name)
    return [t for t in load_tiles() if t.get("page") == page]


def auto_tiles() -> List[Dict]:
    return [t for t in load_tiles() if str(t.get("page","" )).lower() == "auto"]


def default_auto_tiles() -> list[dict]:
    """Built-in app tiles that can auto-paginate across app pages.
    These mirror the original static app buttons.
    """
    def cmd_tile(text, icon, legacy_cmd, style="PRIMARY"):
        return {"page": "Auto", "text": text, "icon": icon, "style": style, "type": "command", "cmd": legacy_cmd}

    tiles = [
        cmd_tile("Notepad", "notepad", "open_notepad"),
        cmd_tile("Discord", "discord", "open_discord", "LIGHT"),
        cmd_tile("Steam", "steam", "open_steam", "DANGER"),
        cmd_tile("CS2", "cs2", "open_counter_strike", "DANGER"),
        cmd_tile("Valorant", "valorant", "open_valorant", "INFO"),
        cmd_tile("Runescape", "runescape", "open_runescape", "INFO"),
        cmd_tile("Minecraft", "minecraft", "open_minecraft", "SUCCESS"),
        cmd_tile("Firefox", "firefox", "open_firefox"),
        cmd_tile("HBO Max", "hbo", "open_hbo", "INFO"),
        cmd_tile("Disney", "disney", "open_disney", "INFO"),
        cmd_tile("Crunchyroll", "anime", "open_anime", "INFO"),
        cmd_tile("YouTube", "youtube", "open_youtube", "INFO"),
        cmd_tile("Twitch", "twitch", "open_twitch", "INFO"),
        cmd_tile("Gmail", "gmail", "open_gmail", "INFO"),
    ]
    return tiles
