"""Walking pixel mascot — simple two-frame loop with direction flip + bob."""
from __future__ import annotations

import math
import random
import tkinter as tk
from PIL import ImageTk

from . import assets

TRANSPARENT_KEY = "#010203"
WALK_FRAME_MS = 220
MOVE_MS       = 40
MOVE_PX       = 2
BOB_MS        = 80
TURN_PROB     = 0.004


class PetSprite:
    def __init__(self, root: tk.Tk, state, on_click):
        self.root = root
        self.state = state
        self.on_click = on_click

        raw = assets.make_frames(scale=4)
        # cache flipped variants for left-facing walk
        from PIL import Image
        self.frames = {
            "right_a": ImageTk.PhotoImage(raw["walk_a"]),
            "right_b": ImageTk.PhotoImage(raw["walk_b"]),
            "left_a":  ImageTk.PhotoImage(raw["walk_a"].transpose(Image.FLIP_LEFT_RIGHT)),
            "left_b":  ImageTk.PhotoImage(raw["walk_b"].transpose(Image.FLIP_LEFT_RIGHT)),
            "sleep":   ImageTk.PhotoImage(raw["sleep"]),
        }
        sample = self.frames["right_a"]
        self.w, self.h = sample.width(), sample.height()

        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.config(bg=TRANSPARENT_KEY)
        try:
            self.win.attributes("-transparentcolor", TRANSPARENT_KEY)
        except tk.TclError:
            pass

        self.label = tk.Label(self.win, image=sample, bg=TRANSPARENT_KEY,
                              bd=0, highlightthickness=0, cursor="hand2")
        self.label.pack()
        self.label.bind("<Button-1>", self._click)
        self.label.bind("<Button-3>", self._click)
        self.label.bind("<B2-Motion>", self._drag_move)

        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        self.x = sw // 2
        self.y = sh - self.h - 100
        self.dir = 1
        self.step_phase = 0
        self.bob_phase = 0.0
        self._place()

        self._step_loop()
        self._bob_loop()
        self._move_loop()

    def _place(self) -> None:
        bob = int(math.sin(self.bob_phase) * 3)
        self.win.geometry(f"{self.w}x{self.h}+{self.x}+{self.y + bob}")

    def _click(self, _evt) -> None:
        self.on_click(self.x, self.y)

    def _drag_move(self, evt) -> None:
        self.x = self.win.winfo_pointerx() - self.w // 2
        self.y = self.win.winfo_pointery() - self.h // 2
        self._place()

    def _current_key(self) -> str:
        if self.state.sleeping:
            return "sleep"
        side = "right" if self.dir > 0 else "left"
        ab = "a" if self.step_phase == 0 else "b"
        return f"{side}_{ab}"

    def _step_loop(self) -> None:
        self.step_phase ^= 1
        self.label.config(image=self.frames[self._current_key()])
        self.root.after(WALK_FRAME_MS, self._step_loop)

    def _bob_loop(self) -> None:
        self.bob_phase = (self.bob_phase + 0.35) % (2 * math.pi)
        self._place()
        self.root.after(BOB_MS, self._bob_loop)

    def _move_loop(self) -> None:
        if not self.state.sleeping:
            self.x += self.dir * MOVE_PX
            sw = self.win.winfo_screenwidth()
            if self.x <= 0:
                self.x = 0
                self.dir = 1
            elif self.x + self.w >= sw:
                self.x = sw - self.w
                self.dir = -1
            elif random.random() < TURN_PROB:
                self.dir *= -1
            self._place()
        self.root.after(MOVE_MS, self._move_loop)
