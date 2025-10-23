import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class AppsPage2(ttk.Frame):
    def __init__(self, parent, icons, show_page, send_command, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.show_page = show_page
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))

        grid_frame = ttk.Frame(self)
        grid_frame.pack(fill="both", expand=True, padx=35, pady=35)

        for i in range(4):
            grid_frame.columnconfigure(i, weight=1)
            grid_frame.rowconfigure(i, weight=1)

        # A different mix of shortcuts
        self.create_grid_button(grid_frame, 0, 0, "Notepad", "notepad", lambda: send_command("open_notepad"))
        self.create_grid_button(grid_frame, 0, 1, "YouTube", "youtube", lambda: send_command("open_youtube"), style=INFO)
        self.create_grid_button(grid_frame, 0, 2, "Twitch", "twitch", lambda: send_command("open_twitch"), style=INFO)
        self.create_grid_button(grid_frame, 0, 3, "Minecraft", "minecraft", lambda: send_command("open_minecraft"), style=SUCCESS)

        self.create_grid_button(grid_frame, 1, 0, "Gmail", "gmail", lambda: send_command("open_gmail"), style=INFO)
        self.create_grid_button(grid_frame, 1, 1, "HBO Max", "hbo", lambda: send_command("open_hbo"), style=INFO)
        self.create_grid_button(grid_frame, 1, 2, "Disney+", "disney", lambda: send_command("open_disney"), style=INFO)
        self.create_grid_button(grid_frame, 1, 3, "Firefox", "firefox", lambda: send_command("open_firefox"))

        self.create_grid_button(grid_frame, 2, 0, "Runescape", "runescape", lambda: send_command("open_runescape"), style=INFO)
        self.create_grid_button(grid_frame, 2, 1, "Valorant", "valorant", lambda: send_command("open_valorant"), style=INFO)
        self.create_grid_button(grid_frame, 2, 2, "Steam", "steam", lambda: send_command("open_steam"), style=DANGER)
        self.create_grid_button(grid_frame, 2, 3, "Discord", "discord", lambda: send_command("open_discord"), style=LIGHT)

        # Extras: Macros, Trackpad
        # Macros button moved to top-right icons; tile removed

        # Arrows are rendered as floating controls in main.py

    def create_grid_button(self, parent, row, col, text, icon_key, command, style=PRIMARY):
        b = ttk.Button(
            parent,
            text=text,
            image=self.icons[icon_key],
            compound=TOP,
            width=max(10, int(12 * self.scale)),
            bootstyle=style,
            command=command,
        )
        pad = int(8 * self.scale)
        b.grid(row=row, column=col, padx=pad, pady=pad, ipadx=int(12 * self.scale), ipady=int(12 * self.scale), sticky="nsew")
