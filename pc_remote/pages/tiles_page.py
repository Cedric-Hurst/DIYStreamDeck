import ttkbootstrap as ttk
import tkinter as tk
from ttkbootstrap.constants import *
from macros import run_macro
from tiles import tile_id
from ui.constants import IconKeys


class TilesPage(ttk.Frame):
    def __init__(self, parent, icons, tiles, send_command, rows=4, cols=4, scale: float = 1.0, on_reorder_range=None, base_index: int = 0, on_reorder_global=None):
        super().__init__(parent)
        self.icons = icons
        self.tiles = tiles or []
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self.rows = int(rows or 4)
        self.cols = int(cols or 4)
        self.on_reorder_range = on_reorder_range
        self.base_index = int(base_index or 0)
        self.on_reorder_global = on_reorder_global
        # Fixed tile size for uniform buttons
        self.tile_w = int(150 * self.scale)
        self.tile_h = int(150 * self.scale)
        self.page_cap = max(1, self.rows * self.cols)

        grid_frame = ttk.Frame(self)
        grid_frame.pack(fill="both", expand=True, padx=35, pady=35)
        self._grid_frame = grid_frame

        for i in range(self.cols):
            grid_frame.columnconfigure(i, weight=1)
        for i in range(self.rows):
            grid_frame.rowconfigure(i, weight=1)

        self._tile_buttons = []  # per index
        self._tile_frames = []
        self._tile_meta = []     # dicts with text/icon/style
        self._render_tiles(grid_frame)
        self._drag = {"index": None, "active": False, "press_after": None, "start": None, "preview": None, "hl_idx": None, "edge_timer": None, "edge_dir": None}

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
        idx = row * self.cols + col
        # Track widgets/meta for highlighting
        while len(self._tile_buttons) <= idx:
            self._tile_buttons.append(None)
            self._tile_frames.append(None)
            self._tile_meta.append(None)
        self._tile_buttons[idx] = b
        self._tile_frames[idx] = tile
        self._tile_meta[idx] = {"text": text, "icon": icon_key, "style": style}
        # Bind both on the tile frame and the button to capture interactions
        for widget in (tile, b):
            widget.bind("<ButtonPress-1>", lambda e, i=idx: self._on_press(e, i), add=True)
            widget.bind("<ButtonRelease-1>", lambda e, i=idx: self._on_release(e, i), add=True)
            widget.bind("<B1-Motion>", lambda e, i=idx: self._on_motion(e, i), add=True)
            # Prevent activating button command if drag is active
            widget.bind("<ButtonRelease-1>", lambda e: ("break" if self._drag.get("active") else None), add=True)

    def _set_highlight(self, idx: int | None):
        # Remove previous
        prev = self._drag.get("hl_idx")
        if prev is not None and 0 <= prev < len(self._tile_buttons):
            btn = self._tile_buttons[prev]
            meta = self._tile_meta[prev]
            try:
                if btn and meta:
                    btn.configure(bootstyle=meta.get("style", PRIMARY))
            except Exception:
                pass
        self._drag["hl_idx"] = None
        # Apply new
        if idx is not None and 0 <= idx < len(self._tile_buttons):
            btn = self._tile_buttons[idx]
            try:
                if btn:
                    btn.configure(bootstyle=INFO)
                self._drag["hl_idx"] = idx
            except Exception:
                pass

    def _point_to_index(self, x_root: int, y_root: int) -> int:
        try:
            gx = self._grid_frame.winfo_rootx()
            gy = self._grid_frame.winfo_rooty()
            w = self._grid_frame.winfo_width()
            h = self._grid_frame.winfo_height()
            if w <= 0 or h <= 0:
                return 0
            relx = max(0, x_root - gx)
            rely = max(0, y_root - gy)
            pad = int(8 * self.scale)
            cw = self.tile_w + pad * 2
            ch = self.tile_h + pad * 2
            col = min(self.cols - 1, max(0, relx // cw))
            row = min(self.rows - 1, max(0, rely // ch))
            idx = int(row) * self.cols + int(col)
            return max(0, min(idx, len(self.tiles) - 1))
        except Exception:
            return 0

    def _on_press(self, e, idx: int):
        self._drag["index"] = idx
        self._drag["active"] = False
        self._drag["start"] = (e.x_root, e.y_root)
        # long press to start drag
        if self._drag.get("press_after") is not None:
            try:
                self.after_cancel(self._drag["press_after"])
            except Exception:
                pass
        self._drag["press_after"] = self.after(200, lambda: self._begin_drag(idx))

    def _begin_drag(self, idx: int):
        # Create floating preview near cursor
        if self._drag.get("active"):
            return
        self._drag["active"] = True
        meta = self._tile_meta[idx] if 0 <= idx < len(self._tile_meta) else {}
        icon_key = meta.get("icon")
        text = meta.get("text", "")
        # Use a toplevel with no border for preview
        top = tk.Toplevel(self.winfo_toplevel())
        try:
            top.overrideredirect(True)
        except Exception:
            pass
        try:
            top.attributes("-topmost", True)
        except Exception:
            pass
        try:
            top.lift()
        except Exception:
            pass
        lbl = ttk.Label(top, text=text, image=self.icons.get(icon_key), compound=TOP, bootstyle=PRIMARY)
        lbl.pack(padx=4, pady=4)
        self._drag["preview"] = top

    def _update_preview(self, e):
        top = self._drag.get("preview")
        if not top:
            return
        try:
            # Offset slightly so cursor isn't hidden
            top.geometry(f"+{e.x_root+10}+{e.y_root+10}")
        except Exception:
            pass

    def _on_motion(self, e, idx: int):
        # Start drag if moved far before long-press delay
        s = self._drag.get("start")
        if not self._drag.get("active") and s is not None:
            if abs(e.x_root - s[0]) > 5 or abs(e.y_root - s[1]) > 5:
                # cancel pending timer and start drag immediately
                pa = self._drag.get("press_after")
                if pa is not None:
                    try:
                        self.after_cancel(pa)
                    except Exception:
                        pass
                    self._drag["press_after"] = None
                self._begin_drag(idx)
        # Move preview and update highlight target if dragging
        if self._drag.get("active"):
            self._update_preview(e)
            # If inside grid, highlight target cell
            gx = self._grid_frame.winfo_rootx()
            gy = self._grid_frame.winfo_rooty()
            w = self._grid_frame.winfo_width()
            h = self._grid_frame.winfo_height()
            if gx <= e.x_root <= gx + w and gy <= e.y_root <= gy + h:
                tgt = self._point_to_index(e.x_root, e.y_root)
                self._set_highlight(tgt)
                # Edge auto-scroll scheduling
                edge_margin = 35
                if e.x_root <= gx + edge_margin:
                    self._schedule_edge_scroll("left", e, w)
                elif e.x_root >= gx + w - edge_margin:
                    self._schedule_edge_scroll("right", e, w)
                else:
                    self._cancel_edge_scroll()
            else:
                self._set_highlight(None)
                self._cancel_edge_scroll()

    def _cancel_edge_scroll(self):
        t = self._drag.get("edge_timer")
        if t is not None:
            try:
                self.after_cancel(t)
            except Exception:
                pass
        self._drag["edge_timer"] = None
        self._drag["edge_dir"] = None

    def _schedule_edge_scroll(self, direction: str, e, grid_width: int):
        if self._drag.get("edge_dir") == direction and self._drag.get("edge_timer") is not None:
            return
        self._cancel_edge_scroll()
        # Trigger after short dwell
        self._drag["edge_dir"] = direction
        self._drag["edge_timer"] = self.after(400, lambda: self._trigger_edge_scroll(direction, e, grid_width))

    def _trigger_edge_scroll(self, direction: str, e, grid_width: int):
        self._drag["edge_timer"] = None
        self._drag["edge_dir"] = None
        if not callable(self.on_reorder_global):
            return
        start = self._drag.get("index")
        if start is None or start >= len(self.tiles):
            return
        # Compute destination global index one page over, aligned by row
        if direction == "left":
            tgt_local = min(len(self.tiles)-1, max(0, self._point_to_index(e.x_root + grid_width, e.y_root)))
            src_global = self.base_index + start
            dst_global = max(0, self.base_index - self.page_cap + tgt_local)
        else:
            tgt_local = min(self.page_cap-1, max(0, self._point_to_index(e.x_root - grid_width, e.y_root)))
            src_global = self.base_index + start
            dst_global = self.base_index + self.page_cap + tgt_local
        try:
            self.on_reorder_global(src_global, dst_global)
        except Exception:
            pass
        # End drag after auto-scroll move
        preview = self._drag.get("preview")
        if preview is not None:
            try:
                preview.destroy()
            except Exception:
                pass
        self._drag["preview"] = None
        self._set_highlight(None)
        self._drag["active"] = False
        self._drag["index"] = None

    def _on_release(self, e, idx: int):
        start = self._drag.get("index")
        pa = self._drag.get("press_after")
        if pa is not None:
            try:
                self.after_cancel(pa)
            except Exception:
                pass
            self._drag["press_after"] = None
        preview = self._drag.get("preview")
        if preview is not None:
            try:
                preview.destroy()
            except Exception:
                pass
        self._drag["preview"] = None
        self._set_highlight(None)
        active = self._drag.get("active")
        self._drag["active"] = False
        self._drag["index"] = None
        if start is None or start >= len(self.tiles):
            return
        # If not dragging, treat as normal click
        if not active:
            return
        # Decide in-page vs cross-page
        gx = self._grid_frame.winfo_rootx()
        gy = self._grid_frame.winfo_rooty()
        w = self._grid_frame.winfo_width()
        h = self._grid_frame.winfo_height()
        margin = 40
        # Cross-page left
        if e.x_root < gx - margin and callable(self.on_reorder_global):
            local_idx = min(len(self.tiles)-1, max(0, start))
            tgt_local = min(len(self.tiles)-1, max(0, self._point_to_index(e.x_root + w, e.y_root)))
            src_global = self.base_index + start
            dst_global = max(0, self.base_index - self.page_cap + tgt_local)
            try:
                self.on_reorder_global(src_global, dst_global)
            except Exception:
                pass
            return
        # Cross-page right
        if e.x_root > gx + w + margin and callable(self.on_reorder_global):
            tgt_local = min(self.page_cap-1, max(0, self._point_to_index(e.x_root - w, e.y_root)))
            src_global = self.base_index + start
            dst_global = self.base_index + self.page_cap + tgt_local
            try:
                self.on_reorder_global(src_global, dst_global)
            except Exception:
                pass
            return
        # In-page reorder
        target = self._point_to_index(e.x_root, e.y_root)
        if target == start:
            return
        t = self.tiles.pop(start)
        self.tiles.insert(target, t)
        if callable(self.on_reorder_range):
            page_ids = [tile_id(x) for x in self.tiles]
            try:
                self.on_reorder_range(self.base_index, page_ids)
            except Exception:
                pass
        for w in list(self._grid_frame.winfo_children()):
            try:
                w.destroy()
            except Exception:
                pass
        for i in range(self.cols):
            self._grid_frame.columnconfigure(i, weight=1)
        for i in range(self.rows):
            self._grid_frame.rowconfigure(i, weight=1)
        self._render_tiles(self._grid_frame)
