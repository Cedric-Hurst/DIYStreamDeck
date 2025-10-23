import platform
import subprocess
import webbrowser


def try_handle(command: str) -> str | None:
    # Open desktop apps
    open_cmds = {
        "open_notepad": ("notepad.exe",),
        "open_steam": (r"D:\\Steam\\steam.exe", "-console"),
        "open_minecraft": (r"C:\\XboxGames\\Minecraft Launcher\\Content\\Minecraft.exe",),
        "open_counter_strike": (r"D:\\Steam\\steamapps\\common\\Counter-Strike Global Offensive\\game\\bin\\win64\\cs2.exe",),
        "open_discord": (r"C:\\Users\\CJ\\AppData\\Local\\Discord\\app-1.0.9212\\Discord.exe",),
        "open_firefox": (r"C:\\Program Files\\Mozilla Firefox\\firefox.exe",),
        "open_valorant": (r"C:\\Riot Games\\VALORANT\\live\\VALORANT.exe",),
        "open_runescape": (r"D:\\Runescape\\JagexLauncher.exe",),
    }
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

