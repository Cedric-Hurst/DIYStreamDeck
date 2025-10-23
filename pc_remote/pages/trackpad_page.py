import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class TrackpadPage(ttk.Frame):
    def __init__(self, parent, icons, show_page, send_command, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.show_page = show_page
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self._last = None

        pad = int(10 * self.scale)
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=pad, pady=pad)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        # Trackpad area (visible with padding and color)
        self.area = ttk.Frame(container, bootstyle=DARK, borderwidth=2)
        # Add 35px padding around the trackpad area to inset it from edges
        self.area.grid(row=0, column=0, sticky="nsew", padx=35, pady=35)
        self.area.bind("<ButtonPress-1>", self._on_press)
        self.area.bind("<B1-Motion>", self._on_move)
        self.area.bind("<ButtonRelease-1>", self._on_release)
        # Two-finger scroll gestures (received as mouse wheel events)
        self.area.bind("<MouseWheel>", self._on_wheel)          # Windows/macOS
        self.area.bind("<Button-4>", lambda e: self._on_wheel_like(+120))  # X11 up
        self.area.bind("<Button-5>", lambda e: self._on_wheel_like(-120))  # X11 down

        # Controls row
        row = ttk.Frame(container)
        row.grid(row=1, column=0, sticky="ew", pady=(pad, 0))
        # Center a sub-row of buttons
        btns = ttk.Frame(row)
        btns.pack(anchor="center")
        ttk.Button(btns, text="Left Click", width=12, command=lambda: self._click("left")).pack(side="left", padx=6)
        ttk.Button(btns, text="Right Click", width=12, command=lambda: self._click("right")).pack(side="left", padx=6)
        ttk.Button(btns, text="Scroll Up", width=10, command=lambda: self._scroll(+3)).pack(side="left", padx=6)
        ttk.Button(btns, text="Scroll Down", width=10, command=lambda: self._scroll(-3)).pack(side="left", padx=6)

        # Removed text field typing area for a cleaner trackpad page

    def _on_press(self, e):
        self._last = (e.x_root, e.y_root)

    def _on_move(self, e):
        if self._last is None:
            self._last = (e.x_root, e.y_root)
            return
        dx = e.x_root - self._last[0]
        dy = e.y_root - self._last[1]
        self._last = (e.x_root, e.y_root)
        if dx or dy:
            self.send_command({"command": "mouse_move", "args": {"dx": int(dx), "dy": int(dy)}})

    def _on_release(self, e):
        self._last = None

    def _click(self, button):
        self.send_command({"command": "mouse_click", "args": {"button": button}})

    def _scroll(self, dy):
        self.send_command({"command": "mouse_scroll", "args": {"dy": dy}})

    # _type removed

    # wheel helpers
    def _on_wheel(self, e):
        try:
            ticks = int(e.delta / 120)
        except Exception:
            ticks = 0
        if ticks:
            self._scroll(ticks)

    def _on_wheel_like(self, delta):
        try:
            ticks = int(delta / 120)
        except Exception:
            ticks = 0
        if ticks:
            self._scroll(ticks)
