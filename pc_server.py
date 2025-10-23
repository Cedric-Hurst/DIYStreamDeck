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


def _handle_structured(cmd: str, args: dict | None):
    args = args or {}

    if cmd == "open_url":
        url = args.get("url")
        if not url:
            return "Invalid url"
        webbrowser.open(str(url))
        return f"Opened URL"

    if cmd == "open_path":
        path = args.get("path")
        if not path:
            return "Invalid path"
        p = str(path)
        try:
            subprocess.Popen([p])
            return "Opened path"
        except Exception as e:
            return f"Error opening: {e}"

    if cmd == "sleep":
        try:
            secs = float(args.get("seconds", 0))
        except Exception:
            secs = 0
        time.sleep(max(0.0, secs))
        return f"Slept {secs:.2f}s"

    # Input helpers (Windows)
    if platform.system() == "Windows":
        user32 = ctypes.windll.user32
        # mouse flags
        MOUSEEVENTF_MOVE = 0x0001
        MOUSEEVENTF_LEFTDOWN = 0x0002
        MOUSEEVENTF_LEFTUP = 0x0004
        MOUSEEVENTF_RIGHTDOWN = 0x0008
        MOUSEEVENTF_RIGHTUP = 0x0010
        MOUSEEVENTF_MIDDLEDOWN = 0x0020
        MOUSEEVENTF_MIDDLEUP = 0x0040
        MOUSEEVENTF_WHEEL = 0x0800
        KEYEVENTF_KEYUP = 0x0002

        def key_vk_for(name: str) -> int | None:
            n = str(name).strip().lower()
            table = {
                # control keys
                "enter": 0x0D, "return": 0x0D,
                "backspace": 0x08, "tab": 0x09, "esc": 0x1B, "escape": 0x1B,
                "space": 0x20, "capslock": 0x14,
                "shift": 0x10, "ctrl": 0x11, "control": 0x11, "alt": 0x12,
                "win": 0x5B, "lwin": 0x5B, "rwin": 0x5C, "menu": 0x5D,
                # arrows + nav
                "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28,
                "insert": 0x2D, "delete": 0x2E,
                "home": 0x24, "end": 0x23, "pageup": 0x21, "pagedown": 0x22,
                # print/scroll/pause
                "printscreen": 0x2C, "prtsc": 0x2C, "scrolllock": 0x91, "pause": 0x13,
                # function keys
                "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74, "f6": 0x75,
                "f7": 0x76, "f8": 0x77, "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B,
                # OEM punctuation (both names and literal chars)
                "`": 0xC0, "backquote": 0xC0, "tilde": 0xC0,
                "-": 0xBD, "minus": 0xBD,
                "=": 0xBB, "equals": 0xBB,
                "[": 0xDB, "lbracket": 0xDB,
                "]": 0xDD, "rbracket": 0xDD,
                "\\": 0xDC, "backslash": 0xDC,
                ";": 0xBA, "semicolon": 0xBA,
                "'": 0xDE, "quote": 0xDE,
                ",": 0xBC, "comma": 0xBC,
                ".": 0xBE, "period": 0xBE,
                "/": 0xBF, "slash": 0xBF,
            }
            if n in table:
                return table[n]
            if len(n) == 1:
                ch = n.upper()
                o = ord(ch)
                if 0x30 <= o <= 0x39 or 0x41 <= o <= 0x5A:
                    return o
            return None

        if cmd == "mouse_move":
            try:
                dx = int(args.get("dx", 0))
                dy = int(args.get("dy", 0))
            except Exception:
                dx, dy = 0, 0
            # relative move
            # get current pos
            pt = ctypes.wintypes.POINT() if hasattr(ctypes, 'wintypes') else None
            if pt is None:
                # fallback: small deltas via mouse_event move
                user32.mouse_event(MOUSEEVENTF_MOVE, dx, dy, 0, 0)
            else:
                ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
                user32.SetCursorPos(pt.x + dx, pt.y + dy)
            return f"Moved {dx},{dy}"

            
        if cmd == "mouse_click":
            b = (args.get("button") or "left").lower()
            if b == "left":
                user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            elif b == "right":
                user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
                user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
            else:
                user32.mouse_event(MOUSEEVENTF_MIDDLEDOWN, 0, 0, 0, 0)
                user32.mouse_event(MOUSEEVENTF_MIDDLEUP, 0, 0, 0, 0)
            return f"Clicked {b}"

        if cmd == "mouse_scroll":
            try:
                dy = int(args.get("dy", 0))
            except Exception:
                dy = 0
            user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, int(dy) * 120, 0)
            return f"Scrolled {dy}"

        if cmd == "key_down":
            k = str(args.get("key", "")).strip()
            vk = key_vk_for(k)
            if vk is None:
                return "Invalid key"
            user32.keybd_event(vk, 0, 0, 0)
            return f"Down {k}"

        if cmd == "key_up":
            k = str(args.get("key", "")).strip()
            vk = key_vk_for(k)
            if vk is None:
                return "Invalid key"
            user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
            return f"Up {k}"

        if cmd == "key_press":
            k = str(args.get("key", "")).strip()
            vk = key_vk_for(k)
            if vk is None:
                return "Invalid key"
            user32.keybd_event(vk, 0, 0, 0)
            user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
            return f"Pressed {k}"

        if cmd == "type_text":
            text = str(args.get("text", ""))
            for ch in text:
                if ch.isalpha():
                    vk = ord(ch.upper())
                    # naive: send shift for uppercase
                    if ch.isupper():
                        user32.keybd_event(0x10, 0, 0, 0)  # shift down
                        user32.keybd_event(vk, 0, 0, 0)
                        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
                        user32.keybd_event(0x10, 0, KEYEVENTF_KEYUP, 0)  # shift up
                    else:
                        user32.keybd_event(vk, 0, 0, 0)
                        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
                elif ch.isdigit():
                    vk = ord(ch)
                    user32.keybd_event(vk, 0, 0, 0)
                    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
                elif ch == ' ':
                    user32.keybd_event(0x20, 0, 0, 0)
                    user32.keybd_event(0x20, 0, KEYEVENTF_KEYUP, 0)
                elif ch == '\n':
                    user32.keybd_event(0x0D, 0, 0, 0)
                    user32.keybd_event(0x0D, 0, KEYEVENTF_KEYUP, 0)
                else:
                    # skip unsupported
                    pass
            return "Typed"

    return "Unknown command"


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
                                            try:
                                                result = _handle_structured(cmd, args)
                                            except Exception as e:
                                                result = f"Error: {e}"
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
