import socket
import subprocess
import platform
import webbrowser
import json
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, ISimpleAudioVolume
from comtypes import CLSCTX_ALL
import ctypes
import time
import os
from pathlib import Path


def _load_env_from_file():
    # Simple .env loader for the server script
    def parse(lines):
        for raw in lines:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if '#' in line:
                line = line.split('#', 1)[0].strip()
            if '=' not in line:
                continue
            k, v = line.split('=', 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            yield k, v

    here = Path(__file__).resolve().parent
    for p in [here, *list(here.parents)[:2]]:
        candidate = p / '.env'
        if candidate.exists():
            try:
                for k, v in parse(candidate.read_text(encoding='utf-8', errors='ignore').splitlines()):
                    if k not in os.environ:
                        os.environ[k] = v
            except Exception:
                pass
            break


_load_env_from_file()

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "9999"))

def handle_command(command):
    print(f"🛠 Executing: {command}")
    # --- Master Volume Handler ---
    if command.startswith("set_volume_"):
        try:
            volume_str = command.replace("set_volume_", "")
            volume_percentage = float(volume_str)
            scalar = max(0.0, min(1.0, volume_percentage / 100.0))

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = interface.QueryInterface(IAudioEndpointVolume)
            volume.SetMasterVolumeLevelScalar(scalar, None)

            print(f"🔊 Master volume set to {int(volume_percentage)}%")
            return f"Master volume set to {int(volume_percentage)}%"
        except Exception as e:
            return f"Error setting master volume: {e}"

    # --- Per-App Volume Handler ---
    elif command.startswith("set_app_volume_"):
        try:
            # Command format: set_app_volume_<appname>_<percent>
            parts = command.split("_")
            if len(parts) < 4:
                return "Invalid app volume command format"

            app_name = parts[3]
            volume_str = parts[-1]
            volume_percentage = float(volume_str)
            scalar = max(0.0, min(1.0, volume_percentage / 100.0))

            sessions = AudioUtilities.GetAllSessions()
            for session in sessions:
                if not session.Process:
                    continue
                process_name = session.Process.name().lower().replace(".exe", "")
                if process_name == app_name.lower():
                    volume = session._ctl.QueryInterface(ISimpleAudioVolume)
                    volume.SetMasterVolume(scalar, None)
                    print(f"🎚️ {app_name} volume set to {int(volume_percentage)}%")
                    return f"{app_name} volume set to {int(volume_percentage)}%"
            return f"⚠️ No active session found for {app_name}"
        except Exception as e:
            return f"Error setting app volume: {e}"

    # --- Master Mute Handler ---
    elif command.startswith("set_master_mute_"):
        try:
            mute_flag = command.replace("set_master_mute_", "").strip()
            mute = bool(int(mute_flag)) if mute_flag.isdigit() else (mute_flag.lower() in ("true", "on", "yes", "y"))
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = interface.QueryInterface(IAudioEndpointVolume)
            volume.SetMute(mute, None)
            return "Master muted" if mute else "Master unmuted"
        except Exception as e:
            return f"Error setting master mute: {e}"

    # --- Per-App Mute Handler ---
    elif command.startswith("set_app_mute_"):
        try:
            # Command format: set_app_mute_<appname>_<0|1>
            parts = command.split("_")
            if len(parts) < 4:
                return "Invalid app mute command format"

            app_name = parts[3]
            mute_flag = parts[-1]
            mute = bool(int(mute_flag)) if mute_flag.isdigit() else (mute_flag.lower() in ("true", "on", "yes", "y"))

            sessions = AudioUtilities.GetAllSessions()
            for session in sessions:
                if not session.Process:
                    continue
                process_name = session.Process.name().lower().replace(".exe", "")
                if process_name == app_name.lower():
                    volume = session._ctl.QueryInterface(ISimpleAudioVolume)
                    volume.SetMute(mute, None)
                    return f"{app_name} muted" if mute else f"{app_name} unmuted"
            return f"No active session found for {app_name}"
        except Exception as e:
            return f"Error setting app mute: {e}"

    elif command == "open_notepad":
        if platform.system() == "Windows":
            subprocess.Popen(["notepad.exe"])
        else:
            return "Notepad not supported on this OS"

    elif command == "open_steam":
        if platform.system() == "Windows":
            subprocess.Popen(["D:\\Steam\\steam.exe", "-console"])
        else:
            return "Steam not supported on this OS"

    elif command == "open_minecraft":
        if platform.system() == "Windows":
            subprocess.Popen(["C:\\XboxGames\\Minecraft Launcher\\Content\\Minecraft.exe"])
        else:
            return "Minecraft not supported on this OS"

    elif command == "open_counter_strike":
        if platform.system() == "Windows":
            subprocess.Popen(["D:\\Steam\\steamapps\\common\\Counter-Strike Global Offensive\\game\\bin\\win64\\cs2.exe"])
        else:
            return "CS2 not supported on this OS"

    elif command == "open_discord":
        if platform.system() == "Windows":
            subprocess.Popen(["C:\\Users\\CJ\\AppData\\Local\\Discord\\app-1.0.9212\\Discord.exe"])
        else:
            return "Discord not supported on this OS"

    elif command == "open_firefox":
        if platform.system() == "Windows":
            subprocess.Popen(["C:\\Program Files\\Mozilla Firefox\\firefox.exe"])
        else:
            return "Discord not supported on this OS"

    elif command == "open_hbo":
        if platform.system() == "Windows":
            webbrowser.open("https://play.hbomax.com/")
        else:
            return "Max not supported on this OS"

    elif command == "open_disney":
        if platform.system() == "Windows":
            webbrowser.open("https://www.disneyplus.com/home")
        else:
            return "Disney not supported on this OS"

    elif command == "open_anime":
        if platform.system() == "Windows":
            webbrowser.open("https://www.crunchyroll.com/discover")
        else:
            return "Anime not supported on this OS"

    elif command == "open_youtube":
        if platform.system() == "Windows":
            webbrowser.open("https://www.youtube.com/")
        else:
            return "YouTube not supported on this OS"

    elif command == "open_twitch":
        if platform.system() == "Windows":
            webbrowser.open("https://www.crunchyroll.com/discover")
        else:
            return "Twitch not supported on this OS"

    elif command == "open_valorant":
        if platform.system() == "Windows":
            subprocess.Popen(["C:\\Riot Games\\VALORANT\\live\\VALORANT.exe"])
        else:
            return "Valorant not supported on this OS"

    elif command == "open_runescape":
        if platform.system() == "Windows":
            subprocess.Popen(["D:\\Runescape\\JagexLauncher.exe"])
        else:
            return "Runescape not supported on this OS"

    elif command == "open_gmail":
        if platform.system() == "Windows":
            webbrowser.open("https://mail.google.com/mail/u/0/#inbox")
        else:
            return "Gmail not supported on this OS"

    # --- Playback Controls ---
    elif command in (
        "media_play_pause",
        "media_skip_forward_10",
        "media_rewind_10",
        "media_rewind_30",
        "media_skip_forward_30",
        "media_next_episode",
    ):
        try:
            # Virtual-Key codes
            VK_MEDIA_PLAY_PAUSE = 0xB3
            VK_MEDIA_NEXT_TRACK = 0xB0
            VK_RIGHT = 0x27
            VK_LEFT = 0x25
            VK_J = 0x4A
            VK_K = 0x4B
            VK_L = 0x4C
            VK_N = 0x4E
            VK_SHIFT = 0x10
            KEYEVENTF_KEYUP = 0x0002

            def press_vk(vk, repeat=1):
                for _ in range(max(1, repeat)):
                    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
                    time.sleep(0.02)

            # Active window title to infer site
            def get_active_title():
                try:
                    hwnd = ctypes.windll.user32.GetForegroundWindow()
                    length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    ctypes.windll.user32.GetWindowTextW(hwnd, buffer, length + 1)
                    return buffer.value or ""
                except Exception:
                    return ""

            title = get_active_title().lower()
            is_youtube = "youtube" in title
            is_netflix = "netflix" in title
            is_disney = "disney" in title
            is_hbo = ("hbo" in title) or ("max" in title) or ("hbomax" in title)
            is_crunchy = "crunchyroll" in title
            is_prime = ("prime video" in title) or ("primevideo" in title) or ("amazon prime" in title)
            site_10s = is_netflix or is_disney or is_hbo or is_crunchy or is_prime

            if command == "media_play_pause":
                if is_youtube:
                    press_vk(VK_K)
                else:
                    press_vk(VK_MEDIA_PLAY_PAUSE)
                return "Play/Pause toggled"
            elif command == "media_skip_forward_10":
                if is_youtube:
                    press_vk(VK_L, repeat=1)
                elif site_10s:
                    press_vk(VK_RIGHT, repeat=1)
                else:
                    press_vk(VK_RIGHT, repeat=2)  # fallback ~10s
                return "+10 seconds"
            elif command == "media_rewind_10":
                if is_youtube:
                    press_vk(VK_J, repeat=1)
                elif site_10s:
                    press_vk(VK_LEFT, repeat=1)
                else:
                    press_vk(VK_LEFT, repeat=2)
                return "-10 seconds"
            elif command == "media_rewind_30":
                if is_youtube:
                    press_vk(VK_J, repeat=3)
                elif site_10s:
                    press_vk(VK_LEFT, repeat=3)
                else:
                    press_vk(VK_LEFT, repeat=6)
                return "-30 seconds"
            elif command == "media_skip_forward_30":
                if is_youtube:
                    press_vk(VK_L, repeat=3)
                elif site_10s:
                    press_vk(VK_RIGHT, repeat=3)
                else:
                    press_vk(VK_RIGHT, repeat=6)
                return "+30 seconds"
            elif command == "media_next_episode":
                if is_youtube or is_crunchy:
                    # Shift+N skips to next video/episode
                    ctypes.windll.user32.keybd_event(VK_SHIFT, 0, 0, 0)
                    press_vk(VK_N)
                    ctypes.windll.user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
                else:
                    # Fallback to media next track
                    press_vk(VK_MEDIA_NEXT_TRACK)
                return "Next episode/track"
        except Exception as e:
            return f"Playback control error: {e}"

    else:
        # Replace shell fallback with explicit unknown to avoid accidental execution
        return "Unknown command"

    return "OK"

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(5)  # Accept up to 5 queued connections
        print(f"📡 PC Command Server listening on port {PORT}")

        while True:
            conn, addr = s.accept()
            print(f"🔗 Connected by {addr}")
            with conn:
                try:
                    data = conn.recv(1024).decode("utf-8").strip()
                    if data:
                        print(f"📥 Received: {data}")
                        response = handle_command(data)
                        conn.sendall(response.encode("utf-8"))
                except Exception as e:
                    print(f"❌ Error handling command: {e}")
            print("🔌 Connection closed")

def _build_structured_response(cmd, args, result, req_id=None):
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

    payload = {
        "status": status,
        "command": cmd,
        "args": args or {},
    }
    if req_id is not None:
        payload["id"] = req_id
    if status == "ok":
        payload["result"] = result
    else:
        payload["error"] = result
    return (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")


def _translate_json_command(cmd, args):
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


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"PC Command Server listening on port {PORT}")

        while True:
            conn, addr = s.accept()
            print(f"Connected by {addr}")
            with conn:
                buffer = ""
                try:
                    while True:
                        chunk = conn.recv(4096)
                        if not chunk:
                            break
                        buffer += chunk.decode("utf-8", errors="ignore")

                        while "\n" in buffer:
                            line, buffer = buffer.split("\n", 1)
                            line = line.strip("\r\n ")
                            if not line:
                                continue

                            if line.startswith("{"):
                                try:
                                    obj = json.loads(line)
                                    req_id = obj.get("id")
                                    cmd = obj.get("command")
                                    args = obj.get("args") if isinstance(obj.get("args"), dict) else {}
                                    if not isinstance(cmd, str) or not cmd:
                                        resp = _build_structured_response(cmd or "", args, "Invalid command", req_id)
                                    else:
                                        legacy = _translate_json_command(cmd, args)
                                        if legacy is None:
                                            result = "Unknown command"
                                        else:
                                            result = handle_command(legacy)
                                        resp = _build_structured_response(cmd, args, result, req_id)
                                except Exception as e:
                                    resp = (json.dumps({
                                        "status": "error",
                                        "error": f"Malformed JSON: {e}",
                                    }) + "\n").encode("utf-8")
                                conn.sendall(resp)
                                continue

                            # Legacy single-line command mode
                            response = handle_command(line)
                            conn.sendall(response.encode("utf-8"))
                except Exception as e:
                    print(f"Error handling connection: {e}")
            print("Connection closed")

if __name__ == "__main__":
    start_server()
