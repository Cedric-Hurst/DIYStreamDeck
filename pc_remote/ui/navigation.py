import math
import time
import ttkbootstrap as ttk
from .constants import (
    IconKeys,
    PageNames,
    NAV_SWIPE_THRESHOLD_PX,
    NAV_SWIPE_MAX_TIME_S,
    NAV_ANIM_FRAMES,
    NAV_ANIM_INTERVAL_MS,
)


class Navigation:
    """Handles page switching, animation, swipe gestures, and nav arrows."""

    def __init__(self, app, container, icons, app_pages):
        self.app = app
        self.container = container
        self.icons = icons
        self.app_pages = app_pages

        self.pages = {}
        self.current_page_name = None
        self.is_animating = False

        # Widgets set later
        self.media_btn = None
        self.nav_left = None
        self.nav_right = None
        self.media_btn_action = None

        # Page indicators (dots)
        self.dots_frame = ttk.Frame(self.container)
        # Optional settings button managed by navigation (visibility)
        self.settings_btn = None

        # Swipe state
        self._swipe = {"x": None, "t": None}

    def set_pages(self, pages_dict):
        self.pages = pages_dict
        for page in self.pages.values():
            page.place_forget()

    def set_widgets(self, media_btn, nav_left, nav_right, settings_btn=None, keyboard_btn=None, trackpad_btn=None, macros_btn=None):
        self.media_btn = media_btn
        self.nav_left = nav_left
        self.nav_right = nav_right
        self.settings_btn = settings_btn
        self.keyboard_btn = keyboard_btn
        self.trackpad_btn = trackpad_btn
        self.macros_btn = macros_btn
        if self.media_btn is not None:
            self.media_btn.bind("<ButtonRelease-1>", self._on_media_click, add=True)

        if self.nav_left is not None:
            self.nav_left.bind("<ButtonRelease-1>", lambda e: self._go_left(), add=True)
        if self.nav_right is not None:
            self.nav_right.bind("<ButtonRelease-1>", lambda e: self._go_right(), add=True)

    def attach_swipe(self):
        self.container.bind("<ButtonPress-1>", self._on_press, add=True)
        self.container.bind("<ButtonRelease-1>", self._on_release, add=True)

    def _on_media_click(self, event=None):
        if callable(self.media_btn_action):
            self.media_btn_action()

    def _on_press(self, event):
        self._swipe["x"] = event.x_root
        self._swipe["t"] = time.time()

    def _on_release(self, event):
        if self._swipe["x"] is None:
            return
        dx = event.x_root - self._swipe["x"]
        dt = time.time() - (self._swipe["t"] or time.time())
        self._swipe["x"], self._swipe["t"] = None, None

        # Only handle on app pages
        if self.current_page_name not in (PageNames.APPS_1, PageNames.APPS_2):
            return

        threshold = NAV_SWIPE_THRESHOLD_PX
        if abs(dx) >= threshold and dt <= NAV_SWIPE_MAX_TIME_S:
            idx = self.app_pages.index(self.current_page_name)
            if dx < 0:  # left
                self.show_page(self.app_pages[(idx + 1) % len(self.app_pages)])
            else:  # right
                self.show_page(self.app_pages[(idx - 1) % len(self.app_pages)])

    def _go_left(self):
        if self.current_page_name in self.app_pages:
            idx = self.app_pages.index(self.current_page_name)
            if idx > 0:
                self.show_page(self.app_pages[idx - 1])

    def _go_right(self):
        if self.current_page_name in self.app_pages:
            idx = self.app_pages.index(self.current_page_name)
            if idx < len(self.app_pages) - 1:
                self.show_page(self.app_pages[idx + 1])

    def update_nav_arrows(self):
        if self.media_btn is None or self.nav_left is None or self.nav_right is None:
            return

        # Only show arrows on app pages; hide on others
        if self.current_page_name not in self.app_pages:
            self.nav_left.place_forget()
            self.nav_right.place_forget()
            # Top-right icon acts as Back to Apps on non-app pages (e.g., Media)
            self.media_btn.config(image=self.icons[IconKeys.APPS])
            self.media_btn_action = lambda: self.show_page(PageNames.APPS_1)
            # Hide dots on non-app pages
            self.dots_frame.place_forget()
            # Hide settings/keyboard/trackpad on non-app pages
            if self.settings_btn is not None:
                self.settings_btn.place_forget()
            if getattr(self, 'keyboard_btn', None) is not None:
                self.keyboard_btn.place_forget()
            if getattr(self, 'trackpad_btn', None) is not None:
                self.trackpad_btn.place_forget()
            if getattr(self, 'macros_btn', None) is not None:
                self.macros_btn.place_forget()
            return

        # On app pages, top-right icon shows Media (mixer)
        self.media_btn.config(image=self.icons[IconKeys.MIXER])
        self.media_btn_action = lambda: self.show_page(PageNames.MEDIA)
        # Ensure stacked icons visible under media icon on app pages
        if self.settings_btn is not None:
            self.settings_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=50)
            self.settings_btn.lift()
        if getattr(self, 'keyboard_btn', None) is not None:
            self.keyboard_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=90)
            self.keyboard_btn.lift()
        if getattr(self, 'trackpad_btn', None) is not None:
            self.trackpad_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=130)
            self.trackpad_btn.lift()
        if getattr(self, 'macros_btn', None) is not None:
            self.macros_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=170)
            self.macros_btn.lift()
        # Show page dots
        self._render_dots()
        self.dots_frame.place(relx=0.5, rely=1.0, anchor="s", y=-12)
        self.dots_frame.lift()
        idx = self.app_pages.index(self.current_page_name)
        if idx == 0:
            # First page: hide left, show right
            self.nav_left.place_forget()
            self.nav_right.place(relx=0.99, rely=0.5, anchor="e")
            self.nav_right.lift()
        elif idx == len(self.app_pages) - 1:
            # Last page: hide right, show left
            self.nav_right.place_forget()
            self.nav_left.place(relx=0.01, rely=0.5, anchor="w")
            self.nav_left.lift()
        else:
            # Middle: show both
            self.nav_left.place(relx=0.01, rely=0.5, anchor="w")
            self.nav_right.place(relx=0.99, rely=0.5, anchor="e")
            self.nav_left.lift()
            self.nav_right.lift()

    def _render_dots(self):
        # Clear
        for w in self.dots_frame.winfo_children():
            w.destroy()
        if not self.app_pages or self.current_page_name not in self.app_pages:
            return
        active = self.app_pages.index(self.current_page_name)
        for i, _ in enumerate(self.app_pages):
            ch = '●' if i == active else '○'
            ttk.Label(self.dots_frame, text=ch, font=("Segoe UI", 12)).pack(side="left", padx=2)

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
        else:  # right
            curr_start, curr_end = 0, width
            next_start, next_end = -width, 0

        # Ensure both are placed
        curr.place(x=curr_start, y=0, relwidth=1, relheight=1)
        nxt.place(x=next_start, y=0, relwidth=1, relheight=1)

        frames = NAV_ANIM_FRAMES
        interval_ms = NAV_ANIM_INTERVAL_MS

        def tick(i=0):
            if i >= frames:
                curr.place_forget()
                nxt.place(x=0, y=0, relwidth=1, relheight=1)
                self.current_page_name = next_name
                self.update_nav_arrows()
                self.is_animating = False
                return
            # Easing (ease-in-out): cosine-based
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
