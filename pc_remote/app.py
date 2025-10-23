import ttkbootstrap as ttk
from ttkbootstrap.constants import *  # noqa: F401,F403
import tkinter as tk  # noqa: F401

from pages.apps_page import AppsPage
from pages.media_page import MediaPage
from pages.apps_page2 import AppsPage2
from icons import load_icons
from network import send_command, check_server_status
from weather import update_weather
from ui.hover import apply_hover_effects
from ui.navigation import Navigation
from ui.status import StatusArea


class RemoteApp:
    def __init__(self):
        # ==== APP CONFIG ====
        self.app = ttk.Window(title="PC Remote", themename="darkly")
        self.app.geometry("800x480")
        self.is_fullscreen = True
        self.app.attributes("-fullscreen", self.is_fullscreen)

        # ==== ICONS ====
        self.icons = load_icons()

        # ==== PAGE SETUP ====
        self.container = ttk.Frame(self.app)
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        self.app_pages = ["AppsPage", "AppsPage2"]

        # Navigation controller
        self.nav = Navigation(self.app, self.container, self.icons, self.app_pages)

        # ==== STATUS AREA ====
        self.status = StatusArea(self.app)

        # ==== FULLSCREEN TOGGLE ====
        self.fullscreen_btn = ttk.Label(self.app, image=self.icons["big"])  # icon-only
        self.fullscreen_btn.configure(cursor="hand2")
        self.fullscreen_btn.bind("<ButtonRelease-1>", lambda e: self.toggle_fullscreen(), add=True)
        self.fullscreen_btn.place(relx=0, rely=1.0, anchor="se", x=35, y=-10)
        self.app.bind("<Escape>", lambda event: self.toggle_fullscreen())

        # Top-right button (icon-only, contextual)
        self.media_btn = ttk.Label(self.app, image=self.icons["mixer"])  # mixer on Apps pages
        self.media_btn.configure(cursor="hand2")
        self.media_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=10)

        # Navigation arrows
        self.nav_left = ttk.Label(self.container, image=self.icons["left_chevron"])  # icon-only
        self.nav_left.configure(cursor="hand2")
        self.nav_right = ttk.Label(self.container, image=self.icons["right_chevron"])  # icon-only
        self.nav_right.configure(cursor="hand2")

        # Hook navigation module
        self.nav.set_widgets(self.media_btn, self.nav_left, self.nav_right)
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
        apply_hover_effects(self.nav_left, lambda: ("left_chevron", "left_chevron_hover"), self.icons)
        apply_hover_effects(self.nav_right, lambda: ("right_chevron", "right_chevron_hover"), self.icons)

        # Build pages (after navigation set up)
        self.pages["AppsPage"] = AppsPage(self.container, self.icons, self.nav.show_page, self._send_with_result_label)
        self.pages["AppsPage2"] = AppsPage2(self.container, self.icons, self.nav.show_page, self._send_with_result_label)
        self.pages["MediaPage"] = MediaPage(self.container, self.icons, self._send_with_result_label, self.nav.show_page)
        self.nav.set_pages(self.pages)

        # Start status updates and show first page
        self.status.start(check_server_status, update_weather)
        self.nav.show_page("AppsPage")

    # ----- helpers and UI logic -----
    def _send_with_result_label(self, cmd):
        return send_command(cmd, self.status.result_label)

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.app.attributes("-fullscreen", self.is_fullscreen)
        self.fullscreen_btn.config(image=self.icons["big"] if self.is_fullscreen else self.icons["small"]) 

    def _media_btn_keys(self):
        if self.nav.current_page_name in self.app_pages:
            return ("mixer", "mixer_hover")
        else:
            return ("apps", "apps_hover")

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
