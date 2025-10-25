"""Centralized app path configuration for launchable desktop apps.

Values are read from environment variables (loaded via pcserver.env.load_env_from_file)
so paths can be customized without changing code. Defaults preserve existing behavior.
"""
from __future__ import annotations

import os

# Environment variable names for each app path
ENV_PATHS = {
    "open_notepad": "APP_PATH_NOTEPAD",
    "open_steam": "APP_PATH_STEAM",
    "open_minecraft": "APP_PATH_MINECRAFT",
    "open_counter_strike": "APP_PATH_CS2",
    "open_discord": "APP_PATH_DISCORD",
    "open_firefox": "APP_PATH_FIREFOX",
    "open_valorant": "APP_PATH_VALORANT",
    "open_runescape": "APP_PATH_RUNESCAPE",
}


# Defaults from previously hardcoded values
DEFAULTS = {
    "open_notepad": ("notepad.exe",),
    "open_steam": (r"D:\\Steam\\steam.exe", "-console"),
    "open_minecraft": (r"C:\\XboxGames\\Minecraft Launcher\\Content\\Minecraft.exe",),
    "open_counter_strike": (
        r"D:\\Steam\\steamapps\\common\\Counter-Strike Global Offensive\\game\\bin\\win64\\cs2.exe",
    ),
    "open_discord": (r"C:\\Users\\CJ\\AppData\\Local\\Discord\\app-1.0.9212\\Discord.exe",),
    "open_firefox": (r"C:\\Program Files\\Mozilla Firefox\\firefox.exe",),
    "open_valorant": (r"C:\\Riot Games\\VALORANT\\live\\VALORANT.exe",),
    "open_runescape": (r"D:\\Runescape\\JagexLauncher.exe",),
}


def open_cmds() -> dict[str, tuple[str, ...]]:
    cmds: dict[str, tuple[str, ...]] = {}
    for key, env_var in ENV_PATHS.items():
        default = DEFAULTS.get(key, ())
        # If default has additional args, only path is overridable; keep args if provided
        if default:
            default_path, *rest = default
        else:
            default_path, rest = "", []
        path = os.getenv(env_var, default_path)
        if not path and not rest:
            continue
        cmds[key] = (path, *rest)
    return cmds

