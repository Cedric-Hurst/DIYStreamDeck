import threading
from datetime import datetime
from ttkbootstrap import Label
import ttkbootstrap as ttk
from .constants import STATUS_CLOCK_INTERVAL_MS, WEATHER_REFRESH_INTERVAL_MS


class StatusArea:
    """Creates status/result labels and weather/time labels, and manages updates."""

    def __init__(self, app):
        self.app = app

        # Weather label (bottom-right)
        self.weather_label = Label(self.app, text="Loading weather...", font=("Segoe UI", 10))
        self.weather_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-30)

        # Date/Time label above weather
        self.date_time_label = Label(self.app, text="", font=("Segoe UI", 10))
        self.date_time_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

        # Status bar (top-left)
        status_frame = ttk.Frame(self.app)
        status_frame.place(relx=0.0, rely=0.0, anchor="nw", x=10, y=10)

        self.result_label = ttk.Label(status_frame, text=">> Waiting for command...", font=("Consolas", 8))
        self.result_label.pack(side="left", pady=5)

        self.server_status_label = ttk.Label(status_frame, text="[Server: Checking...]", font=("Segoe UI", 8))
        self.server_status_label.pack(side="left", pady=5)

    def _update_datetime(self):
        now = datetime.now()
        self.date_time_label.config(text=now.strftime("%a, %b %d  %I:%M %p"))
        self.app.after(STATUS_CLOCK_INTERVAL_MS, self._update_datetime)

    def start(self, check_server_status_fn, update_weather_fn):
        # server status thread
        threading.Thread(
            target=lambda: check_server_status_fn(self.server_status_label),
            daemon=True,
        ).start()
        # weather now + every 10 minutes
        update_weather_fn(self.weather_label)
        self.app.after(WEATHER_REFRESH_INTERVAL_MS, lambda: update_weather_fn(self.weather_label))
        # clock
        self._update_datetime()
