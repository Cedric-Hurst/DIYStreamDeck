def apply_hover_effects(label, get_key, icons):
    """Bind simple hover and press/release effects to a ttk Label used as an icon button.
    get_key() -> (normal_key, hover_key)
    """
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
                label.place_configure(y=y + 1)
        except Exception:
            pass

    def on_release(e=None):
        try:
            info = label.place_info()
            if info and 'y' in info:
                y = int(info['y'])
                label.place_configure(y=y - 1)
        except Exception:
            pass

    label.bind("<Enter>", on_enter, add=True)
    label.bind("<Leave>", on_leave, add=True)
    label.bind("<ButtonPress-1>", on_press, add=True)
    label.bind("<ButtonRelease-1>", on_release, add=True)

