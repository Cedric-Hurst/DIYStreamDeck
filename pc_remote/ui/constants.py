"""Shared UI constants for icon keys, timings, and page names.

Centralizes string literals and magic numbers used across UI modules.
"""

# Icon key names used by icons loaders and UI
class IconKeys:
    # General app tiles / navigation
    APPS = "apps"
    MIXER = "mixer"
    SETTINGS = "settings"
    KEYBOARD = "keyboard"
    TRACKPAD = "trackpad"
    MACROS_ADD = "add"
    NAV_LEFT = "left_chevron"
    NAV_RIGHT = "right_chevron"
    FULLSCREEN_BIG = "big"
    FULLSCREEN_SMALL = "small"

    # Media / playback
    PLAY_PAUSE = "play_pause"
    FORWARD_10 = "forward_10"
    FORWARD_30 = "forward_30"
    REPLAY_10 = "replay_10"
    REPLAY_30 = "replay_30"
    NEXT_EPISODE = "next_episode"


# Navigation/animation timings
NAV_SWIPE_THRESHOLD_PX = 80
NAV_SWIPE_MAX_TIME_S = 0.75
NAV_ANIM_FRAMES = 24
NAV_ANIM_INTERVAL_MS = 12


# Status/refresh timings
STATUS_CLOCK_INTERVAL_MS = 1000
WEATHER_REFRESH_INTERVAL_MS = 600_000


# Page names referenced across modules
class PageNames:
    APPS_1 = "AppsPage"
    APPS_2 = "AppsPage2"
    MEDIA = "MediaPage"
    SETTINGS = "SettingsPage"
    KEYBOARD = "KeyboardPage"
    TRACKPAD = "TrackpadPage"
    MACROS = "MacrosPage"

