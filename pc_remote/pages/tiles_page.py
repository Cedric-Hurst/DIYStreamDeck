import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from macros import run_macro


class TilesPage(ttk.Frame):
    def __init__(self, parent, icons, tiles, send_command, rows=4, cols=4, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.tiles = tiles or []
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self.rows = int(rows or 4)
        self.cols = int(cols or 4)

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
            icon = t.get("icon", "apps")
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
        b = ttk.Button(
            parent,
            text=text,
            image=self.icons.get(icon_key),
            compound=TOP,
            width=max(10, int(12 * self.scale)),
            bootstyle=style,
            command=command,
        )
        pad = int(8 * self.scale)
        b.grid(row=row, column=col, padx=pad, pady=pad, ipadx=int(12 * self.scale), ipady=int(12 * self.scale), sticky="nsew")
