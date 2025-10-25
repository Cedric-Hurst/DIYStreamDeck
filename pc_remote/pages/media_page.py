# pages/media_page.py
import customtkinter as ctk
import os
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume, ISimpleAudioVolume
from comtypes import CLSCTX_ALL
from icons import load_ctk_icons
from ui.constants import IconKeys


class MediaPage(ctk.CTkFrame):
    def __init__(self, parent, icons, send_command, show_page, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.ctk_icons = load_ctk_icons()
        self.send_command = send_command
        self.show_page = show_page
        self.app_sliders = {}
        self.scale = max(0.8, float(scale or 1.0))

        # Style / layout
        self.configure(fg_color=("#1e1e1e", "#121212"))
        # Center content within the page using a 3x3 grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.grid(row=1, column=1)


        # Playback controls row (above mixer)
        self.controls = ctk.CTkFrame(center, fg_color=("#2a2a2a", "#202020"), corner_radius=12)
        pad = int(12 * self.scale)
        self.controls.pack(fill="x", padx=pad, pady=(0, int(8 * self.scale)))
        # lock controls row height to avoid layout jank during hover
        self.controls.configure(height=int(64 * self.scale))
        self.controls.pack_propagate(False)
        self.controls.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        def icon(parent, key, cmd, col):
            img_norm = self.ctk_icons[key]
            lbl = ctk.CTkLabel(parent, image=img_norm, text="")
            # Remove hover image swap; keep simple press/release bounce
            lbl.bind("<ButtonPress-1>", lambda e, l=lbl: l.grid_configure(pady=9))
            lbl.bind("<ButtonRelease-1>", lambda e, l=lbl: l.grid_configure(pady=10))
            # Fire command on release
            lbl.bind("<ButtonRelease-1>", lambda e: cmd(), add=True)
            lbl.grid(row=0, column=col, padx=int(10 * self.scale), pady=int(10 * self.scale))
            return lbl

        # Order: rewind30, rewind10, play/pause, fwd10, fwd30, next
        icon(self.controls, IconKeys.REPLAY_30, lambda: self.send_command("media_rewind_30"), 0)
        icon(self.controls, IconKeys.REPLAY_10, lambda: self.send_command("media_rewind_10"), 1)
        self.play_btn = ctk.CTkLabel(self.controls, image=self.ctk_icons[IconKeys.PLAY_PAUSE], text="")
        # Remove hover swap; keep simple press bounce
        self.play_btn.bind("<ButtonPress-1>", lambda e: self.play_btn.grid_configure(pady=9))
        self.play_btn.bind("<ButtonRelease-1>", lambda e: self.play_btn.grid_configure(pady=10))
        self.play_btn.bind("<ButtonRelease-1>", lambda e: self._on_play_pause(), add=True)
        self.play_btn.grid(row=0, column=2, padx=10, pady=10)
        icon(self.controls, IconKeys.FORWARD_10, lambda: self.send_command("media_skip_forward_10"), 3)
        icon(self.controls, IconKeys.FORWARD_30, lambda: self.send_command("media_skip_forward_30"), 4)
        icon(self.controls, IconKeys.NEXT_EPISODE, lambda: self.send_command("media_next_episode"), 5)

        # Main Volume Mixer Row
        self.mixer_frame = ctk.CTkFrame(center, fg_color=("#2a2a2a", "#202020"), corner_radius=15)
        self.mixer_frame.pack(fill="both", expand=True, padx=pad, pady=pad)
        self.mixer_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6), weight=1)
        self.mixer_frame.grid_rowconfigure(0, weight=1)

        # === Master Volume ===
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        self.master_volume = interface.QueryInterface(IAudioEndpointVolume)
        master_level = self.master_volume.GetMasterVolumeLevelScalar() * 100

        # Use fixed tile size to keep uniform slider areas
        master_tile = ctk.CTkFrame(self.mixer_frame, fg_color=("#2f2f2f", "#1c1c1c"), corner_radius=15, width=int(120 * self.scale), height=int(240 * self.scale))
        master_tile.grid(row=0, column=0, padx=int(12 * self.scale), pady=int(12 * self.scale), sticky="nsew")
        master_tile.grid_propagate(False)

        master_label = ctk.CTkLabel(master_tile, text="Master", font=("Segoe UI", 13, "bold"))
        master_label.pack(pady=(10, 4))

        # Keep master slider height consistent with app sliders
        self.master_slider = ctk.CTkSlider(
            master_tile,
            orientation="vertical",
            from_=0,
            to=100,
            height=int(140 * self.scale),
            width=int(22 * self.scale),
            button_color="#00bfff",
            progress_color="#0078d7",
            fg_color="#3a3a3a",
            command=self.update_master_volume,
        )
        self.master_slider.set(master_level)
        self.master_slider.pack(pady=(5, 5))

        self.master_value_label = ctk.CTkLabel(master_tile, text=f"{int(master_level)}%", font=("Segoe UI", 12))
        self.master_value_label.pack(pady=(0, 4))

        # Master mute toggle
        self.master_mute_btn = ctk.CTkButton(
            master_tile,
            text="Mute" if not self.master_volume.GetMute() else "Unmute",
            width=80,
            command=self.toggle_master_mute,
        )
        self.master_mute_btn.pack(pady=(0, 8))

        # === App Volume Tiles ===
        self.app_frame = ctk.CTkFrame(self.mixer_frame, fg_color=("#2a2a2a", "#202020"), corner_radius=15)
        self.app_frame.grid(row=0, column=1, columnspan=6, sticky="nsew", padx=(5, 10))
        self.app_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)
        self.app_frame.grid_rowconfigure(0, weight=1)

        self.refresh_app_sliders()

    # Update master volume
    def update_master_volume(self, val):
        try:
            volume_level = float(val) / 100
            self.master_volume.SetMasterVolumeLevelScalar(volume_level, None)
            self.master_value_label.configure(text=f"{int(float(val))}%")
            self.send_command(f"set_volume_{int(float(val))}")
        except Exception as e:
            print(f"Error updating master volume: {e}")

    def toggle_master_mute(self):
        try:
            is_muted = bool(self.master_volume.GetMute())
            self.master_volume.SetMute(not is_muted, None)
            self.master_mute_btn.configure(text="Unmute" if not is_muted else "Mute")
            # Inform server
            self.send_command(f"set_master_mute_{1 if not is_muted else 0}")
        except Exception as e:
            print(f"Error toggling master mute: {e}")

    # Refresh App Volume Sliders
    def refresh_app_sliders(self):
        for widget in self.app_frame.winfo_children():
            widget.destroy()

        self.app_sliders = {}
        sessions = AudioUtilities.GetAllSessions()

        col = 0
        for session in sessions:
            if not session.Process:
                continue

            app_name = session.Process.name()
            display_name = os.path.splitext(app_name)[0]
            try:
                vol_iface = session._ctl.QueryInterface(ISimpleAudioVolume)
                level = vol_iface.GetMasterVolume() * 100

                # App tile
                # Fixed-size tiles to keep all sliders uniform
                tile = ctk.CTkFrame(self.app_frame, fg_color=("#2f2f2f", "#1c1c1c"), corner_radius=15, width=int(120 * self.scale), height=int(240 * self.scale))
                tile.grid(row=0, column=col, padx=int(10 * self.scale), pady=int(12 * self.scale), sticky="nsew")
                tile.grid_propagate(False)

                lbl_name = ctk.CTkLabel(tile, text=display_name, font=("Segoe UI", 12), wraplength=100, justify="center")
                lbl_name.pack(pady=(10, 4))

                slider = ctk.CTkSlider(
                    tile,
                    orientation="vertical",
                    from_=0,
                    to=100,
                    height=int(140 * self.scale),
                    width=int(22 * self.scale),
                    button_color="#00aaff",
                    progress_color="#0078d7",
                    fg_color="#3a3a3a",
                    command=lambda val, app=app_name: self.update_app_volume(app, val),
                )
                slider.set(level)
                slider.pack(pady=(5, 5))

                lbl_value = ctk.CTkLabel(tile, text=f"{int(level)}%", font=("Segoe UI", 11))
                lbl_value.pack(pady=(0, 4))

                # App mute toggle
                is_muted = False
                try:
                    is_muted = bool(vol_iface.GetMute())
                except Exception:
                    pass
                mute_btn = ctk.CTkButton(
                    tile,
                    text="Unmute" if is_muted else "Mute",
                    width=80,
                    command=lambda app=app_name: self.toggle_app_mute(app),
                )
                mute_btn.pack(pady=(0, 8))

                self.app_sliders[app_name.lower()] = (slider, vol_iface, lbl_value, mute_btn)
                col += 1
            except Exception as e:
                print(f"Skipping {app_name}: {e}")

    # Update app volume
    def update_app_volume(self, app_name, val):
        app_key = app_name.lower()
        if app_key in self.app_sliders:
            slider, vol_iface, lbl, *_rest = self.app_sliders[app_key]
            try:
                vol_iface.SetMasterVolume(float(val) / 100, None)
                lbl.configure(text=f"{int(float(val))}%")
                clean_name = os.path.splitext(app_name)[0]
                self.send_command(f"set_app_volume_{clean_name}_{int(float(val))}")
            except Exception as e:
                print(f"Error updating {app_name}: {e}")

    def toggle_app_mute(self, app_name):
        app_key = app_name.lower()
        if app_key in self.app_sliders:
            try:
                slider, vol_iface, lbl, mute_btn = self.app_sliders[app_key]
                is_muted = bool(vol_iface.GetMute())
                vol_iface.SetMute(not is_muted, None)
                mute_btn.configure(text="Unmute" if not is_muted else "Mute")
                # Inform server
                clean_name = os.path.splitext(app_name)[0]
                self.send_command(f"set_app_mute_{clean_name}_{1 if not is_muted else 0}")
            except Exception as e:
                print(f"Error toggling mute for {app_name}: {e}")

    def _on_play_pause(self):
        self.send_command("media_play_pause")

