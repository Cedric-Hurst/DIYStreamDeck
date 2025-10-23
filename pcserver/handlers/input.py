import platform
import ctypes
import time
import subprocess
import webbrowser


def try_handle(cmd: str, args: dict) -> str | None:
    if cmd == "open_url":
        url = args.get("url")
        if not url:
            return "Invalid url"
        webbrowser.open(str(url))
        return "Opened URL"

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

    if platform.system() != "Windows":
        return None

    user32 = ctypes.windll.user32
    MOUSEEVENTF_MOVE = 0x0001
    MOUSEEVENTF_LEFTDOWN = 0x0002
    MOUSEEVENTF_LEFTUP = 0x0004
    MOUSEEVENTF_RIGHTDOWN = 0x0008
    MOUSEEVENTF_RIGHTUP = 0x0010
    MOUSEEVENTF_MIDDLEDOWN = 0x0020
    MOUSEEVENTF_MIDDLEUP = 0x0040
    MOUSEEVENTF_WHEEL = 0x0800
    KEYEVENTF_KEYUP = 0x0002

    if cmd == "mouse_move":
        try:
            dx = int(args.get("dx", 0))
            dy = int(args.get("dy", 0))
        except Exception:
            dx, dy = 0, 0
        pt = ctypes.wintypes.POINT() if hasattr(ctypes, 'wintypes') else None
        if pt is None:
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
                if ch.isupper():
                    user32.keybd_event(0x10, 0, 0, 0)  # shift down
                    user32.keybd_event(vk, 0, 0, 0)
                    user32.keybd_event(vk, 0, 0x0002, 0)
                    user32.keybd_event(0x10, 0, 0x0002, 0)  # shift up
                else:
                    user32.keybd_event(vk, 0, 0, 0)
                    user32.keybd_event(vk, 0, 0x0002, 0)
            elif ch.isdigit():
                vk = ord(ch)
                user32.keybd_event(vk, 0, 0, 0)
                user32.keybd_event(vk, 0, 0x0002, 0)
            elif ch == ' ':
                user32.keybd_event(0x20, 0, 0, 0)
                user32.keybd_event(0x20, 0, 0x0002, 0)
            elif ch == '\n':
                user32.keybd_event(0x0D, 0, 0, 0)
                user32.keybd_event(0x0D, 0, 0x0002, 0)
            else:
                # skip unsupported
                pass
        return "Typed"

    return None

