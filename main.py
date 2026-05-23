"""TamaClaude — desktop pet that walks around your screen."""
from __future__ import annotations

import sys
import threading
import tkinter as tk

from tama.state import PetState
from tama.sprite import PetSprite
from tama.menu import PetMenu


TICK_MS = 1000  # state decay tick


def main() -> int:
    root = tk.Tk()
    root.withdraw()  # hide the implicit root window

    state = PetState.load()
    state.last_tick = 0  # restart timer to avoid huge dt after long sleep

    menu = PetMenu(root, state)
    sprite = PetSprite(root, state, on_click=lambda x, y: menu.toggle(x, y))

    def tick():
        state.tick()
        menu.refresh()
        root.after(TICK_MS, tick)

    def save_periodic():
        state.save()
        root.after(15_000, save_periodic)

    def on_quit(_evt=None):
        state.save()
        root.destroy()

    # bind a kill switch — Ctrl+Q on the sprite quits
    sprite.label.bind("<Control-q>", on_quit)
    root.protocol("WM_DELETE_WINDOW", on_quit)

    # optional tray icon (graceful fail if pystray missing)
    try:
        _start_tray(root, on_quit)
    except ImportError:
        pass

    root.after(TICK_MS, tick)
    root.after(15_000, save_periodic)
    root.mainloop()
    state.save()
    return 0


def _start_tray(root: tk.Tk, on_quit) -> None:
    import pystray
    from pystray import MenuItem as Item
    from tama.assets import make_icon

    icon_img = make_icon(scale=2)

    def _quit(icon, _item):
        icon.stop()
        root.after(0, on_quit)

    icon = pystray.Icon("TamaClaude", icon_img, "TamaClaude",
                        menu=pystray.Menu(Item("Quit", _quit)))
    threading.Thread(target=icon.run, daemon=True).start()


if __name__ == "__main__":
    sys.exit(main())
