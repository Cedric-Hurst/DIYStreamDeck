import ttkbootstrap as ttk
from ttkbootstrap.constants import *  # noqa: F401,F403
import tkinter as tk  # noqa: F401
import os
import platform
import ctypes

from pages.media_page import MediaPage
from pages.macros_page import MacrosPage
from pages.trackpad_page import TrackpadPage
from pages.keyboard_page import KeyboardPage
from icons import load_icons
from network import send_command, check_server_status
from weather import update_weather
from ui.hover import apply_hover_effects
from ui.navigation import Navigation
from ui.status import StatusArea
from config import load_env, save_env
from pages.settings_page import SettingsPage
from pages.tiles_page import TilesPage
from tiles import auto_tiles, default_auto_tiles
from ui.constants import IconKeys, PageNames


class RemoteApp:
    def __init__(self):
        # ==== APP CONFIG ====
        # Load environment (for THEME, server, weather)
        try:
            load_env()
        except Exception:
            pass
        theme = os.getenv("THEME", "darkly")
        self.app = ttk.Window(title="PC Remote", themename=theme)
        self.app.geometry("1024x600")
        self.is_fullscreen = True
        self.app.attributes("-fullscreen", self.is_fullscreen)

        # DPI-aware scaling (base) + user text scale
        self.base_scale = self._init_scaling()
        try:
            text_scale = float(os.getenv("TEXT_SCALE", "1.0"))
        except Exception:
            text_scale = 1.0
        self.scale = max(0.8, round(self.base_scale * text_scale, 2))
        # App grid layout
        try:
            self.apps_rows = int(os.getenv("APPS_ROWS", "4"))
            self.apps_cols = int(os.getenv("APPS_COLS", "4"))
        except Exception:
            self.apps_rows, self.apps_cols = 4, 4

        # ==== ICONS ====
        self.icons = load_icons()

        # ==== PAGE SETUP ====
        self.container = ttk.Frame(self.app)
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        self.app_pages = [PageNames.APPS_1, PageNames.APPS_2]

        # Navigation controller
        self.nav = Navigation(self.app, self.container, self.icons, self.app_pages)

        # ==== STATUS AREA ====
        self.status = StatusArea(self.app)

        # ==== FULLSCREEN TOGGLE ====
        self.fullscreen_btn = ttk.Label(self.app, image=self.icons[IconKeys.FULLSCREEN_BIG])  # icon-only
        self.fullscreen_btn.configure(cursor="hand2")
        self.fullscreen_btn.bind("<ButtonRelease-1>", lambda e: self.toggle_fullscreen(), add=True)
        self.fullscreen_btn.place(relx=0, rely=1.0, anchor="se", x=35, y=-10)
        self.app.bind("<Escape>", lambda event: self.toggle_fullscreen())

        # Top-right button (icon-only, contextual)
        self.media_btn = ttk.Label(self.app, image=self.icons[IconKeys.MIXER])  # mixer on Apps pages
        self.media_btn.configure(cursor="hand2")
        self.media_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=10)

        # Settings icon button (icon-only) placed under media button
        self.settings_btn = ttk.Label(self.app, image=self.icons[IconKeys.SETTINGS])
        self.settings_btn.configure(cursor="hand2")
        self.settings_btn.bind("<ButtonRelease-1>", lambda e: self.nav.show_page(PageNames.SETTINGS), add=True)
        self.settings_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=50)

        # Keyboard icon button (icon-only) under settings
        self.keyboard_btn = ttk.Label(self.app, image=self.icons[IconKeys.KEYBOARD])  # requires icons
        self.keyboard_btn.configure(cursor="hand2")
        self.keyboard_btn.bind("<ButtonRelease-1>", lambda e: self.nav.show_page(PageNames.KEYBOARD), add=True)
        self.keyboard_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=90)

        # Trackpad icon button under keyboard
        self.trackpad_btn = ttk.Label(self.app, image=self.icons[IconKeys.TRACKPAD])  # requires icons
        self.trackpad_btn.configure(cursor="hand2")
        self.trackpad_btn.bind("<ButtonRelease-1>", lambda e: self.nav.show_page(PageNames.TRACKPAD), add=True)
        self.trackpad_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=130)

        # Macros icon button under trackpad
        self.macros_btn = ttk.Label(self.app, image=self.icons[IconKeys.MACROS_ADD])  # requires icons
        self.macros_btn.configure(cursor="hand2")
        self.macros_btn.bind("<ButtonRelease-1>", lambda e: self.nav.show_page(PageNames.MACROS), add=True)
        self.macros_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=170)

        # Navigation arrows
        self.nav_left = ttk.Label(self.container, image=self.icons[IconKeys.NAV_LEFT])  # icon-only
        self.nav_left.configure(cursor="hand2")
        self.nav_right = ttk.Label(self.container, image=self.icons[IconKeys.NAV_RIGHT])  # icon-only
        self.nav_right.configure(cursor="hand2")

        # Hook navigation module
        self.nav.set_widgets(self.media_btn, self.nav_left, self.nav_right, self.settings_btn, self.keyboard_btn, self.trackpad_btn, self.macros_btn)
        self.nav.attach_swipe()

        # Hover effects
        apply_hover_effects(
            self.fullscreen_btn,
            lambda: (
                ("big" if self.is_fullscreen else "small"),
                ("big_hover" if self.is_fullscreen else "small_hover"),
            ),
            self.icons,
        )
        apply_hover_effects(self.media_btn, self._media_btn_keys, self.icons)
        apply_hover_effects(self.settings_btn, lambda: ("settings", "settings_hover"), self.icons)
        apply_hover_effects(self.keyboard_btn, lambda: ("keyboard", "keyboard_hover"), self.icons)
        apply_hover_effects(self.trackpad_btn, lambda: ("trackpad", "trackpad_hover"), self.icons)
        apply_hover_effects(self.macros_btn, lambda: ("add", "add_hover"), self.icons)
        apply_hover_effects(self.nav_left, lambda: ("left_chevron", "left_chevron_hover"), self.icons)
        apply_hover_effects(self.nav_right, lambda: ("right_chevron", "right_chevron_hover"), self.icons)

        # Build pages (after navigation set up)
        self._rebuild_pages()

        # Start status updates and show first page
        self.status.start(check_server_status, update_weather)
        self.nav.show_page(PageNames.APPS_1)

        # Settings entry text button removed in favor of icon-only under media button

    # ----- helpers and UI logic -----
    def _send_with_result_label(self, cmd):
        return send_command(cmd, self.status.result_label)

    def _init_scaling(self):
        try:
            if platform.system() == "Windows":
                try:
                    dpi = ctypes.windll.user32.GetDpiForSystem()
                except Exception:
                    # Fallback older Windows: assume 96 DPI
                    dpi = 96
                factor = max(1.0, round(dpi / 96.0, 2))
            else:
                factor = 1.0
            self.app.tk.call('tk', 'scaling', factor)
            return factor
        except Exception:
            return 1.0

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.app.attributes("-fullscreen", self.is_fullscreen)
        self.fullscreen_btn.config(image=self.icons[IconKeys.FULLSCREEN_BIG] if self.is_fullscreen else self.icons[IconKeys.FULLSCREEN_SMALL]) 

    def _media_btn_keys(self):
        if self.nav.current_page_name in self.app_pages:
            return (IconKeys.MIXER, "mixer_hover")
        else:
            return (IconKeys.APPS, "apps_hover")

    def _show_page_instant(self, name):
        for page in self.pages.values():
            page.place_forget()
        self.pages[name].place(x=0, y=0, relwidth=1, relheight=1)
        self.current_page_name = name
        self.update_nav_arrows()

    def _animate_switch(self, curr_name, next_name, direction):
        if self.is_animating:
            return
        self.is_animating = True
        curr = self.pages[curr_name]
        nxt = self.pages[next_name]
        width = self.container.winfo_width() or self.app.winfo_width() or 800

        # Starting positions and targets
        if direction == "left":
            curr_start, curr_end = 0, -width
            next_start, next_end = width, 0
        else:  # right (navigating to previous page)
            curr_start, curr_end = 0, width
            next_start, next_end = -width, 0

        # Ensure both are placed
        curr.place(x=curr_start, y=0, relwidth=1, relheight=1)
        nxt.place(x=next_start, y=0, relwidth=1, relheight=1)

        frames = 24
        interval_ms = 12

        def tick(i=0):
            if i >= frames:
                # Finalize
                curr.place_forget()
                nxt.place(x=0, y=0, relwidth=1, relheight=1)
                self.current_page_name = next_name
                self.update_nav_arrows()
                self.is_animating = False
                return
            # Easing (ease-in-out): cosine based
            t = i / frames
            eased = 0.5 - 0.5 * math.cos(math.pi * t)
            cx = int(round(curr_start + (curr_end - curr_start) * eased))
            nx = int(round(next_start + (next_end - next_start) * eased))
            curr.place(x=cx, y=0, relwidth=1, relheight=1)
            nxt.place(x=nx, y=0, relwidth=1, relheight=1)
            self.app.after(interval_ms, lambda: tick(i + 1))

        tick()

    def show_page(self, name):
        if self.current_page_name in self.app_pages and name in self.app_pages and self.current_page_name != name:
            ci = self.app_pages.index(self.current_page_name)
            ni = self.app_pages.index(name)
            direction = "left" if ni > ci else "right"
            self._animate_switch(self.current_page_name, name, direction)
        else:
            self._show_page_instant(name)

    def update_datetime(self):
        now = datetime.now()
        self.date_time_label.config(text=now.strftime("%a, %b %d  %I:%M %p"))
        self.app.after(1000, self.update_datetime)

    def run(self):
        self.app.mainloop()

    # Settings callback
    def _apply_settings(self, values: dict):
        # Persist to .env and reflect into runtime
        save_env(values)
        # Apply theme live if provided
        theme = values.get("THEME")
        if theme:
            try:
                self.app.style.theme_use(theme)
            except Exception:
                pass
        # Apply text size scale (rebuild pages with new scale)
        if "TEXT_SCALE" in values:
            try:
                text_scale = float(values.get("TEXT_SCALE") or "1.0")
            except Exception:
                text_scale = 1.0
            self.scale = max(0.8, round(self.base_scale * text_scale, 2))
            self._rebuild_pages()
        # Apply app rows/cols
        if "APPS_ROWS" in values or "APPS_COLS" in values:
            try:
                self.apps_rows = int(values.get("APPS_ROWS", self.apps_rows))
                self.apps_cols = int(values.get("APPS_COLS", self.apps_cols))
            except Exception:
                pass
            self._rebuild_pages()

    def _rebuild_pages(self):
        # Remember current page to restore after rebuild
        current = getattr(self.nav, "current_page_name", None)
        # Remove old page widgets
        for p in getattr(self, "pages", {}).values():
            try:
                p.place_forget()
                p.destroy()
            except Exception:
                pass
        # Recreate pages with current scale using tile chunks
        self.pages = {}
        combined = default_auto_tiles() + auto_tiles()
        cap = max(1, self.apps_rows * self.apps_cols)
        chunks = [combined[i:i+cap] for i in range(0, len(combined), cap)] or [[]]
        # First two chunks map to AppsPage and AppsPage2
        self.pages[PageNames.APPS_1] = TilesPage(self.container, self.icons, chunks[0] if len(chunks) > 0 else [], self._send_with_result_label, rows=self.apps_rows, cols=self.apps_cols, scale=self.scale)
        second = chunks[1] if len(chunks) > 1 else []
        self.pages[PageNames.APPS_2] = TilesPage(self.container, self.icons, second, self._send_with_result_label, rows=self.apps_rows, cols=self.apps_cols, scale=self.scale)
        self.pages[PageNames.MEDIA] = MediaPage(self.container, self.icons, self._send_with_result_label, self.nav.show_page, scale=self.scale)
        self.pages[PageNames.SETTINGS] = SettingsPage(self.container, self.icons, self._apply_settings, self.nav.show_page, scale=self.scale, refresh_pages=self._rebuild_pages)
        self.pages[PageNames.MACROS] = MacrosPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale, refresh_pages=self._rebuild_pages)
        self.pages[PageNames.TRACKPAD] = TrackpadPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale)
        self.pages[PageNames.KEYBOARD] = KeyboardPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale)
        # Additional auto pages for remaining chunks beyond first two
        if len(chunks) > 2:
            for idx, chunk in enumerate(chunks[2:], start=1):
                name = f"AppsAuto{idx}"
                self.pages[name] = TilesPage(self.container, self.icons, chunk, self._send_with_result_label, rows=self.apps_rows, cols=self.apps_cols, scale=self.scale)
        self.nav.set_pages(self.pages)
        # Update app_pages for nav arrows/swipe to include auto pages
        auto_names = [k for k in self.pages.keys() if k.startswith("AppsAuto")] 
        self.nav.app_pages = [PageNames.APPS_1, PageNames.APPS_2, *auto_names]
        # Restore previous page if possible
        target = current if current in self.pages else PageNames.APPS_1
        self.nav.show_page(target)

