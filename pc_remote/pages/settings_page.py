import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
import os
try:
    # When running app from pc_remote CWD
    from tiles import load_tiles, save_tiles  # type: ignore
except Exception:
    try:
        from ..tiles import load_tiles, save_tiles  # type: ignore
    except Exception:
        load_tiles = lambda: []  # type: ignore
        def save_tiles(x):  # type: ignore
            return None


class SettingsPage(ttk.Frame):
    def __init__(self, parent, icons, on_save, show_page, scale: float = 1.0, refresh_pages=None):
        super().__init__(parent)
        self.icons = icons
        self.on_save = on_save
        self.show_page = show_page
        self.refresh_pages = refresh_pages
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
        server = ttk.Labelframe(container, text="Server", padding=int(pad/2))
        server.grid(row=1, column=0, sticky="nw", padx=(0, pad), pady=(0, int(pad/2)))
        ttk.Label(server, text="PC IP Address", font=label_font).grid(row=0, column=0, sticky="e", padx=(0, 6), pady=6)
        self.server_ip_var = ttk.StringVar(value=os.getenv("SERVER_IP", "127.0.0.1"))
        ttk.Entry(server, textvariable=self.server_ip_var, width=entry_w).grid(row=0, column=1, sticky="w", pady=6)
        ttk.Label(server, text="PC Port", font=label_font).grid(row=1, column=0, sticky="e", padx=(0, 6), pady=6)
        self.port_var = ttk.StringVar(value=os.getenv("PORT", "9999"))
        ttk.Entry(server, textvariable=self.port_var, width=entry_w).grid(row=1, column=1, sticky="w", pady=6)

        # Right column placed directly on container rows to align with left
        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(1, weight=1)

        appearance = ttk.Labelframe(container, text="Appearance", padding=pad)
        appearance.grid(row=1, column=1, sticky="nsew", pady=(0, pad))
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

        # Layout (Apps pages rows/cols)
        layout = ttk.Labelframe(container, text="Layout", padding=pad)
        layout.grid(row=2, column=1, sticky="nsew", pady=(0, pad))
        ttk.Label(layout, text="App Rows", font=label_font).grid(row=0, column=0, sticky="e", padx=(0, 6), pady=6)
        self.rows_var = ttk.StringVar(value=os.getenv("APPS_ROWS", "4"))
        ttk.Spinbox(layout, from_=2, to=8, textvariable=self.rows_var, width=6).grid(row=0, column=1, sticky="w")
        ttk.Label(layout, text="App Cols", font=label_font).grid(row=1, column=0, sticky="e", padx=(0, 6), pady=6)
        self.cols_var = ttk.StringVar(value=os.getenv("APPS_COLS", "4"))
        ttk.Spinbox(layout, from_=2, to=8, textvariable=self.cols_var, width=6).grid(row=1, column=1, sticky="w")

        weather = ttk.Labelframe(container, text="Weather", padding=pad)
        weather.grid(row=2, column=0, sticky="nsew")

        # Tiles management (delete user tiles) â€” move under Server on the left
        # Ensure left column expands for tiles while Server remains compact
        try:
            container.grid_columnconfigure(0, weight=1)
            container.grid_rowconfigure(1, weight=0)  # Server
            container.grid_rowconfigure(2, weight=1)  # Tiles
        except Exception:
            pass
        tiles_frame = ttk.Labelframe(container, text="Tiles", padding=pad)
        tiles_frame.grid(row=3, column=1, sticky="nsew", pady=(0, 0))
        tiles_frame.grid_columnconfigure(0, weight=1)
        self.tiles_list = tk.Listbox(tiles_frame, height=6)
        self.tiles_list.grid(row=0, column=0, sticky="nsew")
        btns = ttk.Frame(tiles_frame)
        btns.grid(row=0, column=1, sticky="ns", padx=(8, 0))
        ttk.Button(btns, text="Refresh", bootstyle=INFO, width=12, command=self._refresh_tiles_list).pack(pady=(0,6))
        ttk.Button(btns, text="Delete Selected", bootstyle=DANGER, width=12, command=self._delete_selected_tile).pack()
        self._refresh_tiles_list()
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
        btn_row.grid(row=4, column=0, columnspan=2, pady=(pad, 0))
        save_btn = ttk.Button(btn_row, text="Save", bootstyle=SUCCESS, width=max(12, int(14 * self.scale)), command=self._save)
        save_btn.pack(side="left", padx=6)
        reload_btn = ttk.Button(btn_row, text="Reload Tiles", bootstyle=INFO, width=max(12, int(14 * self.scale)), command=self._reload_tiles)
        reload_btn.pack(side="left", padx=6)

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
            "APPS_ROWS": self.rows_var.get().strip(),
            "APPS_COLS": self.cols_var.get().strip(),
        }
        if callable(self.on_save):
            self.on_save(values)
        # Stay on page; user can Close or continue editing
        # If layout changed, trigger a refresh so pagination updates immediately
        if callable(self.refresh_pages) and (values.get("APPS_ROWS") or values.get("APPS_COLS")):
            try:
                self.refresh_pages()
            except Exception:
                pass
    
    def _reload_tiles(self):
        if callable(self.refresh_pages):
            try:
                self.refresh_pages()
            except Exception:
                pass

    # ---- Tiles helpers ----
    def _refresh_tiles_list(self):
        try:
            self._tiles_all = load_tiles() or []
        except Exception:
            self._tiles_all = []
        try:
            self.tiles_list.delete(0, "end")
            self._tile_indices = []
            for i, t in enumerate(self._tiles_all):
                page = t.get("page", "")
                text = t.get("text", "Tile")
                kind = t.get("type", "")
                self.tiles_list.insert("end", f"[{page}] {text} ({kind})")
                self._tile_indices.append(i)
        except Exception:
            pass

    def _delete_selected_tile(self):
        try:
            sel = self.tiles_list.curselection()
            if not sel:
                return
            idx = sel[0]
            original_index = self._tile_indices[idx]
            tiles = load_tiles() or []
            if 0 <= original_index < len(tiles):
                del tiles[original_index]
                save_tiles(tiles)
        except Exception:
            pass
        # Refresh list and app pages
        self._refresh_tiles_list()
        if callable(self.refresh_pages):
            try:
                self.refresh_pages()
            except Exception:
                pass


