from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, ISimpleAudioVolume
from comtypes import CLSCTX_ALL


def try_handle(command: str) -> str | None:
    if command.startswith("set_volume_"):
        try:
            volume_str = command.replace("set_volume_", "")
            volume_percentage = float(volume_str)
            scalar = max(0.0, min(1.0, volume_percentage / 100.0))

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = interface.QueryInterface(IAudioEndpointVolume)
            volume.SetMasterVolumeLevelScalar(scalar, None)
            return f"Master volume set to {int(volume_percentage)}%"
        except Exception as e:
            return f"Error setting master volume: {e}"

    if command.startswith("set_app_volume_"):
        try:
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
                    return f"{app_name} volume set to {int(volume_percentage)}%"
            return f"No active session found for {app_name}"
        except Exception as e:
            return f"Error setting app volume: {e}"

    if command.startswith("set_master_mute_"):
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

    if command.startswith("set_app_mute_"):
        try:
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

    return None

