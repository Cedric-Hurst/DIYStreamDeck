import ctypes
import time


def try_handle(command: str) -> str | None:
    if command not in (
        "media_play_pause",
        "media_skip_forward_10",
        "media_rewind_10",
        "media_rewind_30",
        "media_skip_forward_30",
        "media_next_episode",
    ):
        return None
    try:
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
                press_vk(VK_RIGHT, repeat=2)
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
                ctypes.windll.user32.keybd_event(VK_SHIFT, 0, 0, 0)
                press_vk(VK_N)
                ctypes.windll.user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
            else:
                press_vk(VK_MEDIA_NEXT_TRACK)
            return "Next episode/track"
    except Exception as e:
        return f"Playback control error: {e}"

    return None

