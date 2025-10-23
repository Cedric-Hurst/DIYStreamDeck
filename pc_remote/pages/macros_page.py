import json
import json
import tkinter as tk
from tkinter import filedialog
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from pathlib import Path


MACROS_FILE = Path(__file__).resolve().parent.parent / "macros.json"


class MacrosPage(ttk.Frame):
    def __init__(self, parent, icons, show_page, send_command, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.show_page = show_page
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self._macros = self._load()

        pad = int(10 * self.scale)
        container = ttk.Frame(self)
        # Fixed 35px padding around page edge for comfortable touch targets
        container.pack(fill="both", expand=True, padx=35, pady=35)

        # Left: list of macros
        left = ttk.Frame(container)
        left.pack(side="left", fill="y")
        ttk.Label(left, text="Macros", font=("Segoe UI", max(12, int(14 * self.scale)), "bold")).pack(anchor="w", pady=(0, 6))
        self.listbox = tk.Listbox(left, width=max(24, int(28 * self.scale)), height=14)
        self.listbox.pack()
        self._refresh_list()
        btns = ttk.Frame(left)
        btns.pack(pady=(6, 0))
        ttk.Button(btns, text="Run", bootstyle=SUCCESS, width=8, command=self._run_selected).pack(side="left", padx=4)
        ttk.Button(btns, text="Add", bootstyle=INFO, width=8, command=self._add).pack(side="left", padx=4)
        ttk.Button(btns, text="Rename", bootstyle=SECONDARY, width=8, command=self._rename).pack(side="left", padx=4)
        ttk.Button(btns, text="Delete", bootstyle=DANGER, width=8, command=self._delete).pack(side="left", padx=4)

        # Right: friendly step builder
        right = ttk.Frame(container)
        right.pack(side="left", fill="both", expand=True, padx=(pad, 0))

        # Steps list
        ttk.Label(right, text="Steps").pack(anchor="w")
        self.steps_list = tk.Listbox(right, height=12)
        self.steps_list.pack(fill="both", expand=True)

        controls = ttk.Frame(right)
        controls.pack(fill="x", pady=(6, 0))
        ttk.Button(controls, text="Up", width=6, command=self._step_up).pack(side="left", padx=2)
        ttk.Button(controls, text="Down", width=6, command=self._step_down).pack(side="left", padx=2)
        ttk.Button(controls, text="Remove", width=8, bootstyle=DANGER, command=self._step_remove).pack(side="left", padx=2)
        ttk.Button(controls, text="Save Steps", width=12, bootstyle=SUCCESS, command=self._save_steps).pack(side="right", padx=2)

        # Builder row
        builder = ttk.Labelframe(right, text="Add Step")
        builder.pack(fill="x", pady=(pad, 0))

        ttk.Label(builder, text="Action").grid(row=0, column=0, sticky="e", padx=(6, 6), pady=6)
        self.action_var = ttk.StringVar(value="Open App")
        self.action_combo = ttk.Combobox(builder, textvariable=self.action_var, values=["Open App", "Set Volume", "Open URL", "Sleep"], state="readonly")
        self.action_combo.grid(row=0, column=1, sticky="w", pady=6)
        self.action_combo.bind("<<ComboboxSelected>>", lambda e: self._update_builder_fields())

        # Dynamic fields area
        self.fields = ttk.Frame(builder)
        self.fields.grid(row=1, column=0, columnspan=3, sticky="ew")
        builder.grid_columnconfigure(1, weight=1)
        self._update_builder_fields()

    def _load(self):
        try:
            if MACROS_FILE.exists():
                return json.loads(MACROS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
        return []

    def _save(self):
        try:
            MACROS_FILE.write_text(json.dumps(self._macros, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _refresh_list(self):
        self.listbox.delete(0, "end")
        for m in self._macros:
            self.listbox.insert("end", m.get("name", "Unnamed"))

    def _run_selected(self):
        idx = self.listbox.curselection()
        if not idx:
            return
        m = self._macros[idx[0]]
        for step in m.get("steps", []):
            if isinstance(step, dict) and "command" in step:
                self.send_command(step)

    def _add(self):
        name = self._prompt("Macro Name:")
        if not name:
            return
        steps = self._parse_editor() or []
        self._macros.append({"name": name, "steps": steps})
        self._save()
        self._refresh_list()

    def _rename(self):
        idx = self.listbox.curselection()
        if not idx:
            return
        m = self._macros[idx[0]]
        new_name = self._prompt("Rename Macro:", m.get("name", ""))
        if new_name:
            m["name"] = new_name
        self._save()
        self._refresh_list()
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(idx[0])
        self._load_steps_from_macro(m)

    def _delete(self):
        idx = self.listbox.curselection()
        if not idx:
            return
        del self._macros[idx[0]]
        self._save()
        self._refresh_list()
        self.steps_list.delete(0, "end")

    def _load_steps_from_macro(self, macro):
        self.steps = list(macro.get("steps", []))
        self._render_steps()

    def _render_steps(self):
        self.steps_list.delete(0, "end")
        for s in getattr(self, 'steps', []):
            self.steps_list.insert("end", self._describe_step(s))

    def _describe_step(self, s: dict) -> str:
        cmd = s.get("command")
        args = s.get("args", {})
        if cmd == "open_path":
            return f"Open App: {args.get('path','')}"
        if cmd == "set_volume":
            return f"Set Volume: {args.get('percent','')}%"
        if cmd == "open_url":
            return f"Open URL: {args.get('url','')}"
        if cmd == "sleep":
            return f"Sleep: {args.get('seconds','')}s"
        return json.dumps(s)

    def _update_builder_fields(self):
        for w in self.fields.winfo_children():
            w.destroy()
        act = self.action_var.get()
        if act == "Open App":
            ttk.Label(self.fields, text="Path").grid(row=0, column=0, sticky="e", padx=(6,6), pady=6)
            self.path_var = ttk.StringVar(value="")
            ttk.Entry(self.fields, textvariable=self.path_var).grid(row=0, column=1, sticky="ew", pady=6)
            ttk.Button(self.fields, text="Browse", command=self._browse_path).grid(row=0, column=2, padx=4)
        elif act == "Set Volume":
            ttk.Label(self.fields, text="Percent").grid(row=0, column=0, sticky="e", padx=(6,6), pady=6)
            self.percent_var = ttk.StringVar(value="50")
            ttk.Spinbox(self.fields, from_=0, to=100, textvariable=self.percent_var, width=6).grid(row=0, column=1, sticky="w")
        elif act == "Open URL":
            ttk.Label(self.fields, text="URL").grid(row=0, column=0, sticky="e", padx=(6,6), pady=6)
            self.url_var = ttk.StringVar(value="https://")
            ttk.Entry(self.fields, textvariable=self.url_var).grid(row=0, column=1, sticky="ew", pady=6)
        elif act == "Sleep":
            ttk.Label(self.fields, text="Seconds").grid(row=0, column=0, sticky="e", padx=(6,6), pady=6)
            self.seconds_var = ttk.StringVar(value="1.0")
            ttk.Spinbox(self.fields, from_=0, to=30, increment=0.5, textvariable=self.seconds_var, width=6).grid(row=0, column=1, sticky="w")
        self.fields.grid_columnconfigure(1, weight=1)
        ttk.Button(self.fields, text="Append Step", bootstyle=INFO, command=self._append_step).grid(row=1, column=0, columnspan=3, pady=(6,6))

    def _append_step(self):
        act = self.action_var.get()
        step = None
        if act == "Open App":
            path = getattr(self, 'path_var', ttk.StringVar()).get().strip()
            if path:
                step = {"command": "open_path", "args": {"path": path}}
        elif act == "Set Volume":
            try:
                pct = int(getattr(self, 'percent_var', ttk.StringVar("50")).get())
                step = {"command": "set_volume", "args": {"percent": pct}}
            except Exception:
                pass
        elif act == "Open URL":
            url = getattr(self, 'url_var', ttk.StringVar()).get().strip()
            if url:
                step = {"command": "open_url", "args": {"url": url}}
        elif act == "Sleep":
            try:
                secs = float(getattr(self, 'seconds_var', ttk.StringVar("1.0")).get())
                step = {"command": "sleep", "args": {"seconds": secs}}
            except Exception:
                pass
        if step:
            if not hasattr(self, 'steps'):
                self.steps = []
            self.steps.append(step)
            self._render_steps()

    def _browse_path(self):
        p = filedialog.askopenfilename(filetypes=(("Applications", "*.exe"), ("All files", "*.*")))
        if p:
            self.path_var.set(p)

    def _step_up(self):
        sel = self.steps_list.curselection()
        if not sel:
            return
        i = sel[0]
        if i <= 0:
            return
        self.steps[i-1], self.steps[i] = self.steps[i], self.steps[i-1]
        self._render_steps()
        self.steps_list.selection_set(i-1)

    def _step_down(self):
        sel = self.steps_list.curselection()
        if not sel:
            return
        i = sel[0]
        if i >= len(self.steps)-1:
            return
        self.steps[i+1], self.steps[i] = self.steps[i], self.steps[i+1]
        self._render_steps()
        self.steps_list.selection_set(i+1)

    def _step_remove(self):
        sel = self.steps_list.curselection()
        if not sel:
            return
        i = sel[0]
        del self.steps[i]
        self._render_steps()

    def _save_steps(self):
        idx = self.listbox.curselection()
        if not idx:
            return
        m = self._macros[idx[0]]
        m["steps"] = list(getattr(self, 'steps', []))
        self._save()

    def _prompt(self, title: str, initial: str = ""):
        # Simple inline prompt using a modal Toplevel
        top = tk.Toplevel(self)
        top.title(title)
        e = ttk.Entry(top)
        e.insert(0, initial)
        e.pack(padx=10, pady=10)
        out = {"v": None}
        def ok():
            out["v"] = e.get().strip()
            top.destroy()
        ttk.Button(top, text="OK", command=ok).pack(pady=(0,10))
        e.focus_set()
        top.grab_set()
        top.wait_window()
        return out["v"]
