from PIL import Image, ImageTk
import os
try:
    import customtkinter as ctk
except Exception:
    ctk = None

def load_icon(path, size=(32, 32)):
    base_dir = os.path.dirname(__file__)  # folder where icons.py lives
    full_path = os.path.join(base_dir, path)
    try:
        img = Image.open(full_path).resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        # Fallback: simple placeholder to avoid crashes if file missing
        try:
            img = Image.new("RGBA", size, (96, 96, 96, 255))
            return ImageTk.PhotoImage(img)
        except Exception:
            raise

def load_icons():
    return {
        "firefox": load_icon("icons/firefox.png"),
        "steam": load_icon("icons/steam.png"),
        "minecraft": load_icon("icons/minecraft.png"),
        "discord": load_icon("icons/discord.png"),
        "cs2": load_icon("icons/counter_strike.png"),
        "hbo": load_icon("icons/hbo.png"),
        "disney": load_icon("icons/disney.png"),
        "gmail": load_icon("icons/gmail.png"),
        "anime": load_icon("icons/crunchyroll.png"),
        "valorant": load_icon("icons/valorant.png"),
        "twitch": load_icon("icons/twitch.png"),
        "youtube": load_icon("icons/youtube.png"),
        "spotify": load_icon("icons/spotify.png"),
        "prime": load_icon("icons/prime.png"),
        "runescape": load_icon("icons/runescape.png"),
        "big": load_icon("icons/controls/collapse.png", (25,25)),
        "small": load_icon("icons/controls/expand.png",(25,25)),
        "big_hover": load_icon("icons/controls/collapse.png", (27,27)),
        "small_hover": load_icon("icons/controls/expand.png", (27,27)),
        "mixer": load_icon("icons/controls/mixer.png", (22,22)),
        "apps": load_icon("icons/controls/apps.png", (22,22)),
        "mixer_hover": load_icon("icons/controls/mixer.png", (26,26)),
        "apps_hover": load_icon("icons/controls/apps.png", (26,26)),
        "keyboard": load_icon("icons/controls/keyboard.png", (22,22)),
        "keyboard_hover": load_icon("icons/controls/keyboard.png", (26,26)),
        "trackpad": load_icon("icons/controls/touchpad.png", (22,22)),
        "trackpad_hover": load_icon("icons/controls/touchpad.png", (26,26)),
        "add": load_icon("icons/controls/add.png", (22,22)),
        "add_hover": load_icon("icons/controls/add.png", (26,26)),
        "settings": load_icon("icons/controls/settings.png", (22,22)),
        "settings_hover": load_icon("icons/controls/settings.png", (26,26)),
        "left_chevron": load_icon("icons/controls/left_chevron.png", (26,26)),
        "right_chevron": load_icon("icons/controls/right_chevron.png", (26,26)),
        "left_chevron_hover": load_icon("icons/controls/left_chevron.png", (30,30)),
        "right_chevron_hover": load_icon("icons/controls/right_chevron.png", (30,30)),
        "play_pause": load_icon("icons/controls/play_pause.png", (26,26)),
        "playback": load_icon("icons/controls/playback.png", (22,22)),
        "forward_10": load_icon("icons/controls/forward_10.png", (26,26)),
        "forward_30": load_icon("icons/controls/forward_30.png", (26,26)),
        "replay_10": load_icon("icons/controls/replay_10.png", (26,26)),
        "replay_30": load_icon("icons/controls/replay_30.png", (26,26)),
        "next_episode": load_icon("icons/controls/next_episode.png", (26,26)),
        "notepad": load_icon("icons/notepad.png"),
    }


def load_ctk_icon(path, size=(32, 32)):
    """Return a customtkinter CTkImage for use with CTk widgets.
    Falls back to PhotoImage if customtkinter is unavailable.
    """
    base_dir = os.path.dirname(__file__)
    full_path = os.path.join(base_dir, path)
    try:
        img = Image.open(full_path).resize(size, Image.Resampling.LANCZOS)
    except Exception:
        img = Image.new("RGBA", size, (96, 96, 96, 255))
    if ctk is not None:
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    # Fallback for environments without customtkinter
    return ImageTk.PhotoImage(img)


def load_ctk_icons():
    """Icons sized for CTk widgets (used by MediaPage playback controls)."""
    base = {
        "play_pause": load_ctk_icon("icons/controls/play_pause.png", (26, 26)),
        "replay_10": load_ctk_icon("icons/controls/replay_10.png", (26, 26)),
        "replay_30": load_ctk_icon("icons/controls/replay_30.png", (26, 26)),
        "forward_10": load_ctk_icon("icons/controls/forward_10.png", (26, 26)),
        "forward_30": load_ctk_icon("icons/controls/forward_30.png", (26, 26)),
        "next_episode": load_ctk_icon("icons/controls/next_episode.png", (26, 26)),
    }
    # Hover variants (slightly larger)
    base.update({
        "play_pause_hover": load_ctk_icon("icons/controls/play_pause.png", (30, 30)),
        "replay_10_hover": load_ctk_icon("icons/controls/replay_10.png", (30, 30)),
        "replay_30_hover": load_ctk_icon("icons/controls/replay_30.png", (30, 30)),
        "forward_10_hover": load_ctk_icon("icons/controls/forward_10.png", (30, 30)),
        "forward_30_hover": load_ctk_icon("icons/controls/forward_30.png", (30, 30)),
        "next_episode_hover": load_ctk_icon("icons/controls/next_episode.png", (30, 30)),
    })
    return base
