import platform
import subprocess
import webbrowser
from pcserver.app_paths import open_cmds as configured_open_cmds


def try_handle(command: str) -> str | None:
    # Open desktop apps
    open_cmds = configured_open_cmds()
    if command in open_cmds:
        if platform.system() == "Windows":
            subprocess.Popen(list(open_cmds[command]))
            return "OK"
        return "App not supported on this OS"

    # Websites
    web_cmds = {
        "open_hbo": "https://play.hbomax.com/",
        "open_disney": "https://www.disneyplus.com/home",
        "open_anime": "https://www.crunchyroll.com/discover",
        "open_youtube": "https://www.youtube.com/",
        "open_twitch": "https://www.crunchyroll.com/discover",
        "open_gmail": "https://mail.google.com/mail/u/0/#inbox",
    }
    if command in web_cmds:
        if platform.system() == "Windows":
            webbrowser.open(web_cmds[command])
            return "OK"
        return "URL not supported on this OS"

    return None
