import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from macros import run_macro
from ui.constants import IconKeys


class TilesPage(ttk.Frame):
    def __init__(self, parent, icons, tiles, send_command, rows=4, cols=4, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.tiles = tiles or []
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self.rows = int(rows or 4)
        self.cols = int(cols or 4)
        # Fixed tile size for uniform buttons
        self.tile_w = int(150 * self.scale)
        self.tile_h = int(150 * self.scale)

        grid_frame = ttk.Frame(self)
        grid_frame.pack(fill="both", expand=True, padx=35, pady=35)

        for i in range(self.cols):
            grid_frame.columnconfigure(i, weight=1)
        for i in range(self.rows):
            grid_frame.rowconfigure(i, weight=1)

        self._render_tiles(grid_frame)

    def _render_tiles(self, grid_frame):
        style_map = {
            "PRIMARY": PRIMARY, "INFO": INFO, "SUCCESS": SUCCESS, "DANGER": DANGER,
            "SECONDARY": SECONDARY, "LIGHT": LIGHT,
        }
        r, c = 0, 0
        for t in self.tiles:
            text = t.get("text", "Tile")
            icon = t.get("icon", IconKeys.APPS)
            style = style_map.get(str(t.get("style", "PRIMARY")).upper(), PRIMARY)
            ttype = t.get("type")
            if ttype == "macro":
                name = t.get("macro")
                action = (lambda n=name: run_macro(n, self.send_command))
            elif ttype in ("steps", "macro_steps"):
                steps = t.get("steps", []) or []
                def _run_steps(ss=steps):
                    for st in ss:
                        if isinstance(st, dict) and "command" in st:
                            self.send_command(st)
                action = _run_steps
            elif ttype == "command":
                # command can be legacy string or structured dict
                payload = t.get("cmd")
                action = (lambda p=payload: self.send_command(p))
            else:
                continue
            self._create_button(grid_frame, r, c, text, icon, action, style)
            c += 1
            if c >= self.cols:
                c = 0
                r += 1
            if r >= self.rows:
                break

    def _create_button(self, parent, row, col, text, icon_key, command, style=PRIMARY):
        pad = int(8 * self.scale)
        tile = ttk.Frame(parent, width=self.tile_w, height=self.tile_h)
        tile.grid(row=row, column=col, padx=pad, pady=pad, sticky="nsew")
        try:
            tile.grid_propagate(False)
        except Exception:
            pass
        b = ttk.Button(
            tile,
            text=text,
            image=self.icons.get(icon_key),
            compound=TOP,
            bootstyle=style,
            command=command,
        )
        try:
            b.configure(wraplength=max(60, self.tile_w - int(self.tile_w * 0.35)))
        except Exception:
            pass
        b.pack(fill="both", expand=True, padx=pad//2, pady=pad//2)
