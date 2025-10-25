import json
from pathlib import Path
from typing import List, Dict

TILES_FILE = Path(__file__).resolve().parent / "tiles.json"
ORDER_FILE = Path(__file__).resolve().parent / "tiles_order.json"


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


# ---- Ordering helpers ----

def tile_id(tile: Dict) -> str:
    """Return a stable identifier for a tile used to persist order.
    Preference:
    - command tiles: cmd
    - macro tiles: macro name
    - steps/macro_steps: text or a derived label
    Fallback: text|icon
    """
    t = (tile or {}).copy()
    ttype = str(t.get("type", "")).lower()
    if ttype == "command" and t.get("cmd"):
        return f"cmd:{t['cmd']}"
    if ttype == "macro" and t.get("macro"):
        return f"macro:{t['macro']}"
    if ttype in ("steps", "macro_steps"):
        label = t.get("text") or t.get("name") or "steps"
        return f"steps:{label}"
    # default fallback
    text = t.get("text", "Tile")
    icon = t.get("icon", "")
    return f"tile:{text}|{icon}"


def load_order() -> List[str]:
    try:
        if ORDER_FILE.exists():
            return json.loads(ORDER_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return []


def save_order(order_ids: List[str]) -> None:
    try:
        ORDER_FILE.write_text(json.dumps(order_ids, indent=2), encoding="utf-8")
    except Exception:
        pass


def combined_tiles() -> List[Dict]:
    """Return the combined set of default and user auto tiles."""
    return default_auto_tiles() + auto_tiles()


def combined_tiles_ordered() -> List[Dict]:
    """Return combined tiles ordered by saved tile IDs (if any)."""
    combined = combined_tiles()
    order = load_order()
    if not order:
        return combined
    # map id -> tile (first occurrence wins)
    id_map: Dict[str, Dict] = {}
    remaining: List[Dict] = []
    for t in combined:
        tid = tile_id(t)
        if tid not in id_map:
            id_map[tid] = t
    # Build ordered list by order file, include only IDs that exist
    ordered: List[Dict] = [id_map[tid] for tid in order if tid in id_map]
    # Append any tiles not present in order, preserving original sequence
    seen = {tile_id(t) for t in ordered}
    remaining = [t for t in combined if tile_id(t) not in seen]
    return ordered + remaining


def combined_tile_ids() -> List[str]:
    return [tile_id(t) for t in combined_tiles_ordered()]
