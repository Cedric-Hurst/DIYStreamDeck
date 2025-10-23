import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import os


class SettingsPage(ttk.Frame):
    def __init__(self, parent, icons, on_save, show_page, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.on_save = on_save
        self.show_page = show_page
        self.scale = max(0.8, float(scale or 1.0))

        pad = int(14 * self.scale)
        entry_w = max(22, int(28 * self.scale))
        header_font = ("Segoe UI", max(16, int(20 * self.scale)), "bold")
        label_font = ("Segoe UI", max(12, int(14 * self.scale)))
        style = ttk.Style()
        combo_style = "Settings.TCombobox"
        style.configure(combo_style, font=("Segoe UI", max(12, int(14 * self.scale))))

        container = ttk.Frame(self)
        container.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(container, text="Settings", font=header_font).grid(row=0, column=0, columnspan=2, pady=(0, pad))

        # Left column: Server
        server = ttk.Labelframe(container, text="Server", padding=pad)
        server.grid(row=1, column=0, sticky="nsew", padx=(0, pad), pady=(0, pad))
        ttk.Label(server, text="PC IP Address", font=label_font).grid(row=0, column=0, sticky="e", padx=(0, 6), pady=6)
        self.server_ip_var = ttk.StringVar(value=os.getenv("SERVER_IP", "127.0.0.1"))
        ttk.Entry(server, textvariable=self.server_ip_var, width=entry_w).grid(row=0, column=1, sticky="w", pady=6)
        ttk.Label(server, text="PC Port", font=label_font).grid(row=1, column=0, sticky="e", padx=(0, 6), pady=6)
        self.port_var = ttk.StringVar(value=os.getenv("PORT", "9999"))
        ttk.Entry(server, textvariable=self.port_var, width=entry_w).grid(row=1, column=1, sticky="w", pady=6)

        # Right column: Appearance + Weather
        right = ttk.Frame(container)
        right.grid(row=1, column=1, sticky="nsew")

        appearance = ttk.Labelframe(right, text="Appearance", padding=pad)
        appearance.grid(row=0, column=0, sticky="nsew", pady=(0, pad))
        ttk.Label(appearance, text="Theme", font=label_font).grid(row=0, column=0, sticky="e", padx=(0, 6), pady=6)
        self.theme_var = ttk.StringVar(value=os.getenv("THEME", "darkly"))
        try:
            themes = sorted(set(style.theme_names()))
        except Exception:
            themes = [
                "darkly", "superhero", "solar", "cyborg", "journal",
                "flatly", "morph", "pulse", "litera", "simplex",
            ]
        self.theme_combo = ttk.Combobox(
            appearance,
            textvariable=self.theme_var,
            values=themes,
            width=entry_w,
            state="readonly",
            style=combo_style,
            bootstyle=INFO,
            height=10,
        )
        self.theme_combo.grid(row=0, column=1, sticky="w", pady=6)

        # Text Size dropdown
        ttk.Label(appearance, text="Text Size", font=label_font).grid(row=1, column=0, sticky="e", padx=(0, 6), pady=6)
        def _scale_to_label(s: float) -> str:
            if s <= 0.95:
                return "Small"
            if s >= 1.15:
                return "Large"
            return "Medium"
        try:
            curr_scale = float(os.getenv("TEXT_SCALE", "1.0"))
        except Exception:
            curr_scale = 1.0
        self.text_size_var = ttk.StringVar(value=_scale_to_label(curr_scale))
        self.text_size_combo = ttk.Combobox(
            appearance,
            textvariable=self.text_size_var,
            values=["Small", "Medium", "Large"],
            state="readonly",
            style=combo_style,
            bootstyle=INFO,
            height=6,
        )
        self.text_size_combo.grid(row=1, column=1, sticky="w", pady=6)

        weather = ttk.Labelframe(right, text="Weather", padding=pad)
        weather.grid(row=1, column=0, sticky="nsew")
        ttk.Label(weather, text="API Key", font=label_font).grid(row=0, column=0, sticky="e", padx=(0, 6), pady=6)
        self.weather_key_var = ttk.StringVar(value=os.getenv("WEATHER_API_KEY", ""))
        ttk.Entry(weather, textvariable=self.weather_key_var, width=entry_w).grid(row=0, column=1, sticky="w", pady=6)
        ttk.Label(weather, text="Latitude", font=label_font).grid(row=1, column=0, sticky="e", padx=(0, 6), pady=6)
        self.lat_var = ttk.StringVar(value=os.getenv("WEATHER_LAT", ""))
        ttk.Entry(weather, textvariable=self.lat_var, width=entry_w).grid(row=1, column=1, sticky="w", pady=6)
        ttk.Label(weather, text="Longitude", font=label_font).grid(row=2, column=0, sticky="e", padx=(0, 6), pady=6)
        self.lon_var = ttk.StringVar(value=os.getenv("WEATHER_LON", ""))
        ttk.Entry(weather, textvariable=self.lon_var, width=entry_w).grid(row=2, column=1, sticky="w", pady=6)
        ttk.Label(weather, text="Units", font=label_font).grid(row=3, column=0, sticky="e", padx=(0, 6), pady=6)
        self.units_var = ttk.StringVar(value=os.getenv("WEATHER_UNITS", "imperial"))
        self.units_combo = ttk.Combobox(
            weather,
            textvariable=self.units_var,
            values=["imperial", "metric"],
            width=entry_w,
            state="readonly",
            style=combo_style,
            bootstyle=INFO,
            height=8,
        )
        self.units_combo.grid(row=3, column=1, sticky="w", pady=6)

        # Actions row centered below
        btn_row = ttk.Frame(container)
        btn_row.grid(row=2, column=0, columnspan=2, pady=(pad, 0))
        save_btn = ttk.Button(btn_row, text="Save", bootstyle=SUCCESS, width=max(12, int(14 * self.scale)), command=self._save)
        save_btn.pack(side="left", padx=6)

    def _save(self):
        values = {
            "SERVER_IP": self.server_ip_var.get().strip(),
            "PORT": self.port_var.get().strip(),
            "WEATHER_API_KEY": self.weather_key_var.get().strip(),
            "WEATHER_LAT": self.lat_var.get().strip(),
            "WEATHER_LON": self.lon_var.get().strip(),
            "WEATHER_UNITS": (self.units_var.get().strip() or "imperial"),
            "THEME": (self.theme_var.get().strip() or "darkly"),
            "TEXT_SCALE": str({"Small": 0.9, "Medium": 1.0, "Large": 1.2}.get(self.text_size_var.get(), 1.0)),
        }
        if callable(self.on_save):
            self.on_save(values)
        # Stay on page; user can Close or continue editing
