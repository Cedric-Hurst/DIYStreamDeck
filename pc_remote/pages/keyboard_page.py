import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class KeyboardPage(ttk.Frame):
    def __init__(self, parent, icons, show_page, send_command, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.show_page = show_page
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        self._shift = False

        pad = int(8 * self.scale)
        # Keyboard button style for better visibility on smaller screens
        style = ttk.Style()
        style.configure("Keyboard.TButton", font=("Segoe UI", max(10, int(13 * self.scale))), padding=max(4, int(6 * self.scale)))

        # Center keyboard vertically while allowing horizontal expansion
        # Use a three-row grid: top spacer, keyboard row, bottom spacer
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        container = ttk.Frame(self, padding=pad)
        container.grid(row=1, column=0, sticky="ew", padx=35)
        # Wider grid to accommodate full layout
        for i in range(18):
            container.grid_columnconfigure(i, weight=1)

        def key_btn(text, col, row, colspan=1, boot=SECONDARY, cmd=None):
            # No fixed width: let grid sizing expand keys with window
            b = ttk.Button(container, text=text, bootstyle=boot, style="Keyboard.TButton", command=cmd)
            # Live press feedback
            def on_press(e=None, btn=b):
                try:
                    btn.configure(bootstyle=SUCCESS)
                except Exception:
                    pass
            def on_release(e=None, btn=b, orig=boot):
                try:
                    btn.configure(bootstyle=orig)
                except Exception:
                    pass
            b.bind("<ButtonPress-1>", on_press, add=True)
            b.bind("<ButtonRelease-1>", on_release, add=True)
            b.grid(row=row, column=col, columnspan=colspan, padx=pad, pady=pad, sticky="nsew")
            return b

        # Row 0: Esc + Function keys + Print/Scroll/Pause
        row = 0
        key_btn("Esc", 0, row, boot=DANGER, cmd=lambda: self._press_special("esc"))
        for i, f in enumerate(["F1","F2","F3","F4","F5","F6","F7","F8","F9","F10","F11","F12"]):
            key_btn(f, 2 + i, row, cmd=lambda c=f: self._press_special(c.lower()))
        key_btn("PrtSc", 15, row, cmd=lambda: self._press_special("prtsc"))
        key_btn("ScrLk", 16, row, cmd=lambda: self._press_special("scrolllock"))
        key_btn("Pause", 17, row, cmd=lambda: self._press_special("pause"))

        # Row 1: ` 1..0 - = Backspace
        row = 1
        key_btn("`", 0, row, cmd=lambda: self._press_special("`"))
        for i, ch in enumerate(["1","2","3","4","5","6","7","8","9","0","-","="]):
            key_btn(ch, 1 + i, row, cmd=lambda c=ch: self._press_char_or_oem(c))
        key_btn("Backspace", 13, row, colspan=5, boot=WARNING, cmd=lambda: self._press_special("backspace"))

        # Row 2
        row = 2
        key_btn("Tab", 0, row, colspan=2, boot=INFO, cmd=lambda: self._press_special("tab"))
        for idx, ch in enumerate(["q","w","e","r","t","y","u","i","o","p","[","]","\\"]):
            # brackets/backslash via OEM
            if ch in ("[", "]", "\\"):
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_special(c))
            else:
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_char(c))

        # Row 3
        row = 3
        key_btn("Caps", 0, row, colspan=2, boot=SECONDARY, cmd=lambda: self._press_special("capslock"))
        for idx, ch in enumerate(["a","s","d","f","g","h","j","k","l",";","'"]):
            if ch in (";","'"):
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_special(c))
            else:
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_char(c))
        key_btn("Enter", 13, row, colspan=5, boot=SUCCESS, cmd=lambda: self._press_special("enter"))

        # Row 4
        row = 4
        self.shift_btn = key_btn("Shift", 0, row, colspan=2, boot=PRIMARY, cmd=self._toggle_shift)
        for idx, ch in enumerate(["z","x","c","v","b","n","m",",",".","/"]):
            if ch in (",", ".", "/"):
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_special(c))
            else:
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_char(c))
        key_btn("Shift", 12, row, colspan=6, boot=PRIMARY, cmd=self._toggle_shift)

        # Row 5 controls
        row = 5
        # Bottom row: Ctrl Win Alt Space Alt Menu Ctrl + Arrows
        key_btn("Ctrl", 0, row, colspan=2, cmd=lambda: self._press_special("ctrl"))
        key_btn("Win", 2, row, cmd=lambda: self._press_special("win"))
        key_btn("Alt", 3, row, cmd=lambda: self._press_special("alt"))
        key_btn("Space", 4, row, colspan=6, boot=INFO, cmd=lambda: self._press_space())
        key_btn("Alt", 10, row, cmd=lambda: self._press_special("alt"))
        key_btn("Menu", 11, row, cmd=lambda: self._press_special("menu"))
        key_btn("Ctrl", 12, row, colspan=2, cmd=lambda: self._press_special("ctrl"))
        key_btn("Left", 14, row, cmd=lambda: self._press_special("left"))
        key_btn("Up", 15, row, cmd=lambda: self._press_special("up"))
        key_btn("Down", 16, row, cmd=lambda: self._press_special("down"))
        key_btn("Right", 17, row, cmd=lambda: self._press_special("right"))

    def _toggle_shift(self):
        self._shift = not self._shift
        # Visual cue
        style = SUCCESS if self._shift else PRIMARY
        try:
            self.shift_btn.configure(bootstyle=style)
        except Exception:
            pass

    def _press_char(self, ch: str):
        c = ch.upper() if self._shift and len(ch) == 1 else ch
        self.send_command({"command": "type_text", "args": {"text": c}})

    def _press_char_or_oem(self, ch: str):
        # digits go via type_text; '-' '=' via OEM key_press
        if ch.isdigit():
            return self._press_char(ch)
        if ch in ("-", "="):
            return self._press_special("minus" if ch == "-" else "equals")
        return self._press_char(ch)

    def _press_space(self):
        # Prefer type_text for compatibility
        self.send_command({"command": "type_text", "args": {"text": " "}})

    def _press_special(self, key: str):
        self.send_command({"command": "key_press", "args": {"key": key}})
