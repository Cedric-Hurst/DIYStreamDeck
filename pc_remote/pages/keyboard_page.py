import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class KeyboardPage(ttk.Frame):
    def __init__(self, parent, icons, show_page, send_command, scale: float = 1.0):
        super().__init__(parent)
        self.icons = icons
        self.show_page = show_page
        self.send_command = send_command
        self.scale = max(0.8, float(scale or 1.0))
        # Sticky modifiers: 'shift', 'ctrl', 'alt', 'win'
        self._mods = set()
        self._caps_active = False

        pad = int(8 * self.scale)
        # Keyboard button style for better visibility on smaller screens
        style = ttk.Style()
        # Tweak built-in styles so size remains consistent across states
        common_font = ("Segoe UI", max(10, int(13 * self.scale)))
        common_pad = max(4, int(6 * self.scale))
        style.configure("dark.TButton", font=common_font, padding=common_pad)
        style.configure("success.TButton", font=common_font, padding=common_pad)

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

        def key_btn(text, col, row, colspan=1, boot=SECONDARY, cmd=None, transient=True):
            # No fixed width: let grid sizing expand keys with window
            # Force all keys to use DARK background for consistency
            b = ttk.Button(container, text=text, bootstyle=DARK, command=cmd)
            if transient:
                # Add subtle color change on press/release without resizing
                def on_press(e=None, btn=b):
                    try:
                        btn.configure(bootstyle=SUCCESS)
                    except Exception:
                        pass
                def on_release(e=None, btn=b):
                    try:
                        btn.configure(bootstyle=DARK)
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
        # Removed PrtSc / ScrLk / Pause for smaller screens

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
        self.caps_btn = key_btn("Caps", 0, row, colspan=2, boot=SECONDARY, cmd=lambda: self._toggle_caps(self.caps_btn), transient=False)
        for idx, ch in enumerate(["a","s","d","f","g","h","j","k","l",";","'"]):
            if ch in (";","'"):
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_special(c))
            else:
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_char(c))
        key_btn("Enter", 13, row, colspan=5, boot=SUCCESS, cmd=lambda: self._press_special("enter"))

        # Row 4
        row = 4
        self.shift_btn = key_btn("Shift", 0, row, colspan=2, boot=PRIMARY, cmd=lambda: self._toggle_mod("shift", self.shift_btn), transient=False)
        for idx, ch in enumerate(["z","x","c","v","b","n","m",",",".","/"]):
            if ch in (",", ".", "/"):
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_special(c))
            else:
                key_btn(ch, 2 + idx, row, cmd=lambda c=ch: self._press_char(c))
        key_btn("Shift", 12, row, colspan=6, boot=PRIMARY, cmd=lambda: self._toggle_mod("shift", self.shift_btn), transient=False)

        # Row 5 controls
        row = 5
        # Bottom row: Ctrl Win Alt Space Alt Menu Ctrl (arrows removed for smaller screens)
        self.ctrl_btn = key_btn("Ctrl", 0, row, colspan=2, cmd=lambda: self._toggle_mod("ctrl", self.ctrl_btn), transient=False)
        self.win_btn = key_btn("Win", 2, row, cmd=lambda: self._toggle_mod("win", self.win_btn), transient=False)
        self.alt_btn = key_btn("Alt", 3, row, cmd=lambda: self._toggle_mod("alt", self.alt_btn), transient=False)
        key_btn("Space", 4, row, colspan=6, boot=INFO, cmd=lambda: self._press_space())
        self.alt_r_btn = key_btn("Alt", 10, row, cmd=lambda: self._toggle_mod("alt", self.alt_r_btn), transient=False)
        key_btn("Menu", 11, row, cmd=lambda: self._press_special("menu"))
        self.ctrl_r_btn = key_btn("Ctrl", 12, row, colspan=2, cmd=lambda: self._toggle_mod("ctrl", self.ctrl_r_btn), transient=False)
        # Arrows removed

    def _toggle_mod(self, mod: str, btn):
        if mod in self._mods:
            # release
            self._mods.remove(mod)
            self.send_command({"command": "key_up", "args": {"key": mod}})
            try:
                btn.configure(bootstyle=DARK)
            except Exception:
                pass
        else:
            # hold
            self._mods.add(mod)
            self.send_command({"command": "key_down", "args": {"key": mod}})
            try:
                btn.configure(bootstyle=SUCCESS)
            except Exception:
                pass

    def _toggle_caps(self, btn):
        # Toggle CapsLock state via single press; track visual state like Alt key
        self._caps_active = not self._caps_active
        self.send_command({"command": "key_press", "args": {"key": "capslock"}})
        try:
            btn.configure(bootstyle=SUCCESS if self._caps_active else DARK)
        except Exception:
            pass

    def _press_char(self, ch: str):
        # If any modifiers (ctrl/alt/win/shift) are active, send keypress with modifiers
        if self._mods:
            self._send_with_mods(ch)
        else:
            self.send_command({"command": "type_text", "args": {"text": ch}})

    def _press_char_or_oem(self, ch: str):
        # digits go via type_text; '-' '=' via OEM key_press
        if ch.isdigit():
            return self._press_char(ch)
        if ch in ("-", "="):
            return self._press_special("minus" if ch == "-" else "equals")
        return self._press_char(ch)

    def _press_space(self):
        if self._mods:
            self._send_with_mods("space", special=True)
        else:
            # Prefer type_text for compatibility
            self.send_command({"command": "type_text", "args": {"text": " "}})

    def _press_special(self, key: str):
        # Send with active modifiers if any
        if self._mods:
            self._send_with_mods(key, special=True)
        else:
            self.send_command({"command": "key_press", "args": {"key": key}})

    def _send_with_mods(self, key: str, special: bool = False):
        # Assume modifiers already held down on server (we sent key_down on toggle)
        # Just send the key press; if shift is active, treat as single-use and release after.
        self.send_command({"command": "key_press", "args": {"key": key}})
        if "shift" in self._mods:
            # Release shift after single use (sticky behavior)
            self._mods.remove("shift")
            self.send_command({"command": "key_up", "args": {"key": "shift"}})
            # Restore shift button to DARK
            try:
                self.shift_btn.configure(bootstyle=DARK)
            except Exception:
                pass
