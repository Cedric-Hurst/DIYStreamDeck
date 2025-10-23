import threading
import time
import math
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
from datetime import datetime
from pages.apps_page import AppsPage
from pages.media_page import MediaPage
from pages.apps_page2 import AppsPage2
from icons import load_icons
from network import send_command, check_server_status
from weather import update_weather

# ==== APP CONFIG ====
app = ttk.Window(title="PC Remote", themename="darkly")
app.geometry("800x480")
app.attributes("-fullscreen", True)

# ==== ICONS ====
icons = load_icons()

# ==== PAGE SETUP ====
container = ttk.Frame(app)
container.pack(fill="both", expand=True)

pages = {}
current_page_name = None
is_animating = False
app_pages = ["AppsPage", "AppsPage2"]


def _show_page_instant(name):
    for page in pages.values():
        page.place_forget()
    pages[name].place(x=0, y=0, relwidth=1, relheight=1)
    global current_page_name
    current_page_name = name
    update_nav_arrows()


def _animate_switch(curr_name, next_name, direction):
    global is_animating
    if is_animating:
        return
    is_animating = True
    curr = pages[curr_name]
    nxt = pages[next_name]
    width = container.winfo_width() or app.winfo_width() or 800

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
            global current_page_name
            current_page_name = next_name
            update_nav_arrows()
            # End animation
            global is_animating
            is_animating = False
            return
        # Easing (ease-in-out): cosine based
        t = i / frames
        eased = 0.5 - 0.5 * math.cos(math.pi * t)
        cx = int(round(curr_start + (curr_end - curr_start) * eased))
        nx = int(round(next_start + (next_end - next_start) * eased))
        curr.place(x=cx, y=0, relwidth=1, relheight=1)
        nxt.place(x=nx, y=0, relwidth=1, relheight=1)
        app.after(interval_ms, lambda: tick(i + 1))

    tick()


def show_page(name):
    global current_page_name
    if current_page_name in app_pages and name in app_pages and current_page_name != name:
        # infer direction based on linear order (no wrap)
        ci = app_pages.index(current_page_name)
        ni = app_pages.index(name)
        direction = "left" if ni > ci else "right"
        _animate_switch(current_page_name, name, direction)
    else:
        _show_page_instant(name)


# Wrap send_command to include the result label so responses display
def send_with_result_label(cmd):
    return send_command(cmd, result_label)


pages["AppsPage"] = AppsPage(container, icons, show_page, send_with_result_label)
pages["AppsPage2"] = AppsPage2(container, icons, show_page, send_with_result_label)
pages["MediaPage"] = MediaPage(container, icons, send_with_result_label, show_page)
for page in pages.values():
    page.place_forget()

# ==== WEATHER ====
from ttkbootstrap import Label

weather_label = Label(app, text="Loading weather...", font=("Segoe UI", 10))
weather_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-30)

# Date/Time label above weather (updates every second)
date_time_label = Label(app, text="", font=("Segoe UI", 10))
date_time_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

def update_datetime():
    now = datetime.now()
    # Example: Tue, Oct 22  03:45 PM
    date_time_label.config(text=now.strftime("%a, %b %d  %I:%M %p"))
    app.after(1000, update_datetime)

# ==== STATUS BAR ====
status_frame = ttk.Frame(app)
status_frame.place(relx=0.0, rely=0.0, anchor="nw", x=10, y=10)

result_label = ttk.Label(status_frame, text=">> Waiting for command...", font=("Consolas", 8))
result_label.pack(side="left", pady=5)

server_status_label = ttk.Label(status_frame, text="[Server: Checking...]", font=("Segoe UI", 8))
server_status_label.pack(side="left", pady=5)

# ==== FULLSCREEN TOGGLE ====
is_fullscreen = True


def toggle_fullscreen():
    global is_fullscreen
    is_fullscreen = not is_fullscreen
    app.attributes("-fullscreen", is_fullscreen)
    fullscreen_btn.config(image=icons["big"] if is_fullscreen else icons["small"])


# Icon-only fullscreen toggle (no themed background)
fullscreen_btn = ttk.Label(app, image=icons["big"])
fullscreen_btn.configure(cursor="hand2")
fullscreen_btn.bind("<ButtonRelease-1>", lambda e: toggle_fullscreen(), add=True)
fullscreen_btn.place(relx=0, rely=1.0, anchor="se", x=35, y=-10)
app.bind("<Escape>", lambda event: toggle_fullscreen())

# Top-right button (icon-only, contextual)
media_btn = ttk.Label(app, image=icons["mixer"])  # mixer on Apps pages
media_btn.configure(cursor="hand2")

# Click handler uses a dynamic action set by update_nav_arrows
media_btn_action = None
def _on_media_click(event=None):
    if callable(media_btn_action):
        media_btn_action()
media_btn.bind("<ButtonRelease-1>", _on_media_click, add=True)

media_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=10)


# Basic swipe detection on the container for touch/drag
_swipe = {"x": None, "t": None}


def _on_press(event):
    _swipe["x"] = event.x_root
    _swipe["t"] = time.time()


def _on_release(event):
    if _swipe["x"] is None:
        return
    dx = event.x_root - _swipe["x"]
    dt = time.time() - (_swipe["t"] or time.time())
    _swipe["x"], _swipe["t"] = None, None

    # Only handle on app pages
    if current_page_name not in ("AppsPage", "AppsPage2"):
        return

    threshold = 80  # pixels
    if abs(dx) >= threshold and dt <= 0.75:
        # Left swipe -> next, Right swipe -> prev
        idx = app_pages.index(current_page_name)
        if dx < 0:  # left
            show_page(app_pages[(idx + 1) % len(app_pages)])
        else:  # right
            show_page(app_pages[(idx - 1) % len(app_pages)])


container.bind("<ButtonPress-1>", _on_press, add=True)
container.bind("<ButtonRelease-1>", _on_release, add=True)

# Floating navigation arrows (do not move during animation)


def _go_left():
    if current_page_name in app_pages:
        idx = app_pages.index(current_page_name)
        if idx > 0:
            show_page(app_pages[idx - 1])


def _go_right():
    if current_page_name in app_pages:
        idx = app_pages.index(current_page_name)
        if idx < len(app_pages) - 1:
            show_page(app_pages[idx + 1])


nav_left = ttk.Label(container, image=icons["left_chevron"])  # icon-only
nav_left.configure(cursor="hand2")
nav_left.bind("<ButtonRelease-1>", lambda e: _go_left(), add=True)
nav_right = ttk.Label(container, image=icons["right_chevron"])  # icon-only
nav_right.configure(cursor="hand2")
nav_right.bind("<ButtonRelease-1>", lambda e: _go_right(), add=True)

# Hover/click effects for ttk icon-only labels
def _apply_hover_effects(label, get_key):
    # get_key should return (normal_key, hover_key) for current state
    def on_enter(e=None):
        normal, hover = get_key()
        if hover in icons:
            label.config(image=icons[hover])
    def on_leave(e=None):
        normal, hover = get_key()
        label.config(image=icons[normal])
    def on_press(e=None):
        try:
            info = label.place_info()
            if info and 'y' in info:
                y = int(info['y'])
                label.place_configure(y=y+1)
        except Exception:
            pass
    def on_release(e=None):
        try:
            info = label.place_info()
            if info and 'y' in info:
                y = int(info['y'])
                label.place_configure(y=y-1)
        except Exception:
            pass
    label.bind("<Enter>", on_enter, add=True)
    label.bind("<Leave>", on_leave, add=True)
    label.bind("<ButtonPress-1>", on_press, add=True)
    label.bind("<ButtonRelease-1>", on_release, add=True)

# Apply to fullscreen icon (depends on fullscreen state)
_apply_hover_effects(
    fullscreen_btn,
    lambda: (
        ("big" if is_fullscreen else "small"),
        ("big_hover" if is_fullscreen else "small_hover")
    ),
)

# Apply to media icon (depends on current page)
def _media_btn_keys():
    if current_page_name in app_pages:
        return ("mixer", "mixer_hover")
    else:
        return ("apps", "apps_hover")
_apply_hover_effects(media_btn, _media_btn_keys)

# Apply to nav arrows
_apply_hover_effects(nav_left, lambda: ("left_chevron", "left_chevron_hover"))
_apply_hover_effects(nav_right, lambda: ("right_chevron", "right_chevron_hover"))


def update_nav_arrows():
    global media_btn_action
    # Only show arrows on app pages; hide on others
    if current_page_name not in app_pages:
        nav_left.place_forget()
        nav_right.place_forget()
        # Top-right icon acts as Back to Apps on non-app pages (e.g., Media)
        media_btn.config(image=icons["apps"])
        media_btn_action = lambda: show_page("AppsPage")
        return
    # On app pages, top-right icon shows Media (mixer)
    media_btn.config(image=icons["mixer"])
    media_btn_action = lambda: show_page("MediaPage")
    idx = app_pages.index(current_page_name)
    if idx == 0:
        # First page: hide left, show right
        nav_left.place_forget()
        nav_right.place(relx=0.99, rely=0.5, anchor="e")
        nav_right.lift()
    elif idx == len(app_pages) - 1:
        # Last page: hide right, show left
        nav_right.place_forget()
        nav_left.place(relx=0.01, rely=0.5, anchor="w")
        nav_left.lift()
    else:
        # Middle (if more pages ever added): show both
        nav_left.place(relx=0.01, rely=0.5, anchor="w")
        nav_right.place(relx=0.99, rely=0.5, anchor="e")
        nav_left.lift()
        nav_right.lift()


# ==== THREADS & STARTUP ====
threading.Thread(target=lambda: check_server_status(server_status_label), daemon=True).start()
update_weather(weather_label)
app.after(600000, lambda: update_weather(weather_label))
update_datetime()
show_page("AppsPage")

app.mainloop()
