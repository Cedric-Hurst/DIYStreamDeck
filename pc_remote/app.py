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

        # Navigation controller (handles page switching + animations)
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

        # Build pages (Navigation manages showing/hiding/animating them)
        self._rebuild_pages()

        # Start status (clock/server/weather) and show first page via Navigation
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
        from tiles import combined_tiles_ordered, combined_tile_ids, save_order
        combined = combined_tiles_ordered()
        cap = max(1, self.apps_rows * self.apps_cols)
        chunks = [combined[i:i+cap] for i in range(0, len(combined), cap)] or [[]]
        # First two chunks map to AppsPage and AppsPage2
        self.pages[PageNames.APPS_1] = TilesPage(
            self.container, self.icons, chunks[0] if len(chunks) > 0 else [], self._send_with_result_label,
            rows=self.apps_rows, cols=self.apps_cols, scale=self.scale,
            on_reorder_range=self._on_page_reorder, base_index=0,
            on_reorder_global=self._on_global_reorder
        )
        second = chunks[1] if len(chunks) > 1 else []
        self.pages[PageNames.APPS_2] = TilesPage(
            self.container, self.icons, second, self._send_with_result_label,
            rows=self.apps_rows, cols=self.apps_cols, scale=self.scale,
            on_reorder_range=self._on_page_reorder, base_index=cap,
            on_reorder_global=self._on_global_reorder
        )
        self.pages[PageNames.MEDIA] = MediaPage(self.container, self.icons, self._send_with_result_label, self.nav.show_page, scale=self.scale)
        self.pages[PageNames.SETTINGS] = SettingsPage(self.container, self.icons, self._apply_settings, self.nav.show_page, scale=self.scale, refresh_pages=self._rebuild_pages)
        self.pages[PageNames.MACROS] = MacrosPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale, refresh_pages=self._rebuild_pages)
        self.pages[PageNames.TRACKPAD] = TrackpadPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale)
        self.pages[PageNames.KEYBOARD] = KeyboardPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label, scale=self.scale)
        # Additional auto pages for remaining chunks beyond first two
        if len(chunks) > 2:
            for idx, chunk in enumerate(chunks[2:], start=1):
                name = f"AppsAuto{idx}"
                base = cap * (idx + 1)  # after first two chunks
                self.pages[name] = TilesPage(
                    self.container, self.icons, chunk, self._send_with_result_label,
                    rows=self.apps_rows, cols=self.apps_cols, scale=self.scale,
                    on_reorder_range=self._on_page_reorder, base_index=base,
                    on_reorder_global=self._on_global_reorder
                )
        self.nav.set_pages(self.pages)
        # Update app_pages for nav arrows/swipe to include auto pages
        auto_names = [k for k in self.pages.keys() if k.startswith("AppsAuto")] 
        self.nav.app_pages = [PageNames.APPS_1, PageNames.APPS_2, *auto_names]
        # Restore previous page if possible
        target = current if current in self.pages else PageNames.APPS_1
        self.nav.show_page(target)

    def _on_page_reorder(self, base_index: int, page_ids: list[str]):
        try:
            from tiles import combined_tile_ids, save_order
            ids = combined_tile_ids()
            base = int(base_index or 0)
            n = len(page_ids or [])
            if n <= 0:
                return
            # Guard slice bounds
            if base < 0:
                base = 0
            if base + n > len(ids):
                n = max(0, len(ids) - base)
            ids[base:base+n] = page_ids[:n]
            save_order(ids)
        except Exception:
            pass

    def _on_global_reorder(self, src_index: int, dst_index: int):
        try:
            from tiles import combined_tile_ids, save_order
            ids = combined_tile_ids()
            if not ids:
                return
            s = max(0, min(int(src_index), len(ids)-1))
            d = max(0, min(int(dst_index), len(ids)-1))
            if s == d:
                return
            item = ids.pop(s)
            ids.insert(d, item)
            save_order(ids)
            # Rebuild pages to reflect cross-page move and navigate to target page
            cap = max(1, self.apps_rows * self.apps_cols)
            target_page_idx = d // cap
            self._rebuild_pages()
            # Map page index -> page name
            if target_page_idx == 0:
                target_name = PageNames.APPS_1
            elif target_page_idx == 1:
                target_name = PageNames.APPS_2
            else:
                target_name = f"AppsAuto{target_page_idx - 1}"
            try:
                self.nav.show_page(target_name)
            except Exception:
                pass
        except Exception:
            pass

