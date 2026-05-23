"""Popup panel — rounded dark window with State / Usage tabs and Pets submenu."""
from __future__ import annotations

import tkinter as tk
from PIL import ImageTk

from . import usage as usage_mod
from . import assets

BG_KEY    = "#010203"     # transparent color key
PANEL_BG  = "#1f2024"
SOFT_BG   = "#2a2b30"
FG        = "#ececec"
FG_DIM    = "#9a9aa1"
ACCENT    = "#d97757"      # Claude orange
ACCENT_HI = "#f5a684"
BAR_BG    = "#3a3b40"

PANEL_W   = 300
PANEL_H   = 360
SUB_W     = 170
SUB_H     = 110
RADIUS    = 14
SHADOW_PAD = 10            # must match assets.make_rounded_panel padding


class PetMenu:
    def __init__(self, root: tk.Tk, state):
        self.root = root
        self.state = state
        self.win: tk.Toplevel | None = None
        self.submenu: tk.Toplevel | None = None
        self.tab = "state"
        self.touchbar = tk.BooleanVar(value=False)
        self._bg_img: ImageTk.PhotoImage | None = None
        self._sub_bg_img: ImageTk.PhotoImage | None = None

    # ---------- lifecycle ----------
    def toggle(self, x: int, y: int) -> None:
        if self.win and self.win.winfo_exists():
            self.close()
            return
        self.open(x, y)

    def open(self, x: int, y: int) -> None:
        self.close()

        self.win = tk.Toplevel(self.root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.config(bg=BG_KEY)
        try:
            self.win.attributes("-transparentcolor", BG_KEY)
        except tk.TclError:
            pass

        total_w = PANEL_W + SHADOW_PAD * 2
        total_h = PANEL_H + SHADOW_PAD * 2

        self.canvas = tk.Canvas(self.win, width=total_w, height=total_h,
                                bg=BG_KEY, bd=0, highlightthickness=0)
        self.canvas.pack()

        self._bg_img = ImageTk.PhotoImage(
            assets.make_rounded_panel(PANEL_W, PANEL_H, radius=RADIUS,
                                      fill=(31, 32, 36, 255),
                                      border=(58, 59, 64, 255))
        )
        self.canvas.create_image(0, 0, anchor="nw", image=self._bg_img)

        # content frame placed inside rounded area
        self.body = tk.Frame(self.win, bg=PANEL_BG)
        self.canvas.create_window(SHADOW_PAD + 1, SHADOW_PAD + 1,
                                  anchor="nw", window=self.body,
                                  width=PANEL_W - 2, height=PANEL_H - 2)
        self._build_content()

        # placement
        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        px = max(8, min(sw - total_w - 8, x - 40))
        py = max(8, min(sh - total_h - 8, y - total_h + 20))
        self.win.geometry(f"{total_w}x{total_h}+{px}+{py}")

        self.win.bind("<FocusOut>", self._maybe_close)
        self.win.focus_set()

    def close(self) -> None:
        if self.submenu and self.submenu.winfo_exists():
            self.submenu.destroy()
        self.submenu = None
        if self.win and self.win.winfo_exists():
            self.win.destroy()
        self.win = None

    def refresh(self) -> None:
        if not (self.win and self.win.winfo_exists()):
            return
        for w in self.body.winfo_children():
            w.destroy()
        self._build_content()

    # ---------- content ----------
    def _build_content(self) -> None:
        pad = 16

        header = tk.Frame(self.body, bg=PANEL_BG)
        header.pack(fill="x", padx=pad, pady=(pad, 4))
        tk.Label(header, text="TamaClaude", bg=PANEL_BG, fg=FG,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        gear = tk.Label(header, text="⚙", bg=PANEL_BG, fg=FG_DIM,
                        font=("Segoe UI", 13), cursor="hand2")
        gear.pack(side="right")
        gear.bind("<Button-1>", lambda _e: self.close())

        # tabs
        tabs = tk.Frame(self.body, bg=PANEL_BG)
        tabs.pack(fill="x", padx=pad, pady=(6, 8))
        self._tab_btn(tabs, "State", "state")
        self._tab_btn(tabs, "Usage", "usage")

        body = tk.Frame(self.body, bg=PANEL_BG)
        body.pack(fill="x", padx=pad)
        if self.tab == "state":
            self._build_state(body)
        else:
            self._build_usage(body)

        tk.Frame(self.body, bg=SOFT_BG, height=1).pack(fill="x", padx=pad, pady=(12, 8))
        tk.Label(self.body, text="Actions", bg=PANEL_BG, fg=FG_DIM,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=pad)

        actions = tk.Frame(self.body, bg=PANEL_BG)
        actions.pack(fill="x", padx=pad, pady=(4, pad))
        self._action_row(actions, "🐾", "Pets", arrow=True,
                         on_click=self._open_pets_submenu)
        self._toggle_row(actions, "▭", "Touch bar mode", self.touchbar)

    # ---------- tabs ----------
    def _tab_btn(self, parent: tk.Frame, label: str, key: str) -> None:
        active = self.tab == key
        bg = SOFT_BG if active else PANEL_BG
        fg = FG if active else FG_DIM
        btn = tk.Label(parent, text=label, bg=bg, fg=fg, padx=14, pady=5,
                       font=("Segoe UI", 10, "bold" if active else "normal"),
                       cursor="hand2")
        btn.pack(side="left", padx=(0, 6))
        btn.bind("<Button-1>", lambda _e, k=key: self._switch_tab(k))

    def _switch_tab(self, key: str) -> None:
        if key == self.tab:
            return
        self.tab = key
        self.refresh()

    # ---------- state ----------
    def _build_state(self, parent: tk.Frame) -> None:
        s = self.state
        self._bar(parent, "△", "Hunger",    s.hunger)
        self._bar(parent, "♡", "Happiness", s.happiness)
        self._bar(parent, "☼", "Energy",    s.energy)

    def _bar(self, parent: tk.Frame, icon: str, label: str, value: float) -> None:
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(fill="x", pady=(0, 10))
        top = tk.Frame(row, bg=PANEL_BG)
        top.pack(fill="x")
        tk.Label(top, text=icon, bg=PANEL_BG, fg=FG_DIM,
                 font=("Segoe UI", 11)).pack(side="left")
        tk.Label(top, text=label, bg=PANEL_BG, fg=FG,
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=(8, 0))
        tk.Label(top, text=f"{int(value)}%", bg=PANEL_BG, fg=FG,
                 font=("Segoe UI", 10)).pack(side="right")

        bar_bg = tk.Frame(row, bg=BAR_BG, height=6)
        bar_bg.pack(fill="x", pady=(6, 0))
        # use update_idletasks so winfo_width is accurate? safer to compute from PANEL_W
        inner_w = PANEL_W - 32  # 16 padding each side
        fill_w = max(2, int(inner_w * value / 100))
        fill = tk.Frame(bar_bg, bg=ACCENT, height=6, width=fill_w)
        fill.place(x=0, y=0)

    # ---------- usage ----------
    def _build_usage(self, parent: tk.Frame) -> None:
        try:
            u = usage_mod.summarize(days=7)
        except Exception as e:
            tk.Label(parent, text=f"Usage error: {type(e).__name__}",
                     bg=PANEL_BG, fg=FG_DIM, font=("Segoe UI", 9),
                     wraplength=PANEL_W - 40, justify="left").pack(anchor="w")
            return

        self._kv(parent, "Window",   f"Last {u['days']} days")
        self._kv(parent, "Messages", f"{u['messages']:,}")
        self._kv(parent, "Input",    f"{u['input']:,} tok")
        self._kv(parent, "Output",   f"{u['output']:,} tok")
        self._kv(parent, "Cache R",  f"{u.get('cache_r', 0):,} tok")
        self._kv(parent, "Cost",     f"${u['cost']:.2f}")

    def _kv(self, parent: tk.Frame, k: str, v: str) -> None:
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(fill="x", pady=3)
        tk.Label(row, text=k, bg=PANEL_BG, fg=FG_DIM,
                 font=("Segoe UI", 10)).pack(side="left")
        tk.Label(row, text=v, bg=PANEL_BG, fg=FG,
                 font=("Segoe UI", 10, "bold")).pack(side="right")

    # ---------- action rows ----------
    def _action_row(self, parent: tk.Frame, icon: str, label: str,
                    arrow: bool = False, on_click=None) -> None:
        row = tk.Frame(parent, bg=SOFT_BG, height=30, cursor="hand2")
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        tk.Label(row, text=icon, bg=SOFT_BG, fg=FG,
                 font=("Segoe UI", 11)).pack(side="left", padx=10)
        tk.Label(row, text=label, bg=SOFT_BG, fg=FG,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        if arrow:
            tk.Label(row, text="›", bg=SOFT_BG, fg=FG_DIM,
                     font=("Segoe UI", 13)).pack(side="right", padx=10)
        if on_click:
            for w in (row, *row.winfo_children()):
                w.bind("<Button-1>", lambda _e, r=row: on_click(r))

    def _toggle_row(self, parent: tk.Frame, icon: str, label: str,
                    var: tk.BooleanVar) -> None:
        row = tk.Frame(parent, bg=PANEL_BG, height=28)
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        tk.Label(row, text=icon, bg=PANEL_BG, fg=FG_DIM,
                 font=("Segoe UI", 11)).pack(side="left", padx=10)
        tk.Label(row, text=label, bg=PANEL_BG, fg=FG,
                 font=("Segoe UI", 10)).pack(side="left")

        knob_bg = tk.Frame(row, bg=BAR_BG, width=34, height=16)
        knob_bg.pack(side="right", padx=10)
        knob_bg.pack_propagate(False)
        knob = tk.Frame(knob_bg, bg="#7a7a82", width=14, height=14)
        knob.place(x=2, y=1)

        def flip(_e=None):
            var.set(not var.get())
            knob.place(x=18 if var.get() else 2, y=1)
            knob.config(bg=ACCENT if var.get() else "#7a7a82")

        for w in (knob_bg, knob, row):
            w.bind("<Button-1>", flip)

    # ---------- pets submenu ----------
    def _open_pets_submenu(self, anchor_row: tk.Frame) -> None:
        if self.submenu and self.submenu.winfo_exists():
            self.submenu.destroy()
            self.submenu = None
            return

        sub = tk.Toplevel(self.root)
        sub.overrideredirect(True)
        sub.attributes("-topmost", True)
        sub.config(bg=BG_KEY)
        try:
            sub.attributes("-transparentcolor", BG_KEY)
        except tk.TclError:
            pass
        self.submenu = sub

        total_w = SUB_W + SHADOW_PAD * 2
        total_h = SUB_H + SHADOW_PAD * 2

        canv = tk.Canvas(sub, width=total_w, height=total_h,
                         bg=BG_KEY, bd=0, highlightthickness=0)
        canv.pack()
        self._sub_bg_img = ImageTk.PhotoImage(
            assets.make_rounded_panel(SUB_W, SUB_H, radius=12,
                                      fill=(42, 43, 48, 255),
                                      border=(72, 73, 78, 255))
        )
        canv.create_image(0, 0, anchor="nw", image=self._sub_bg_img)

        body = tk.Frame(sub, bg=SOFT_BG)
        canv.create_window(SHADOW_PAD + 1, SHADOW_PAD + 1,
                           anchor="nw", window=body,
                           width=SUB_W - 2, height=SUB_H - 2)

        for icon, label, fn in (
            ("🍖", "Feed", self._do_feed),
            ("⚽", "Play", self._do_play),
            ("⏰", "Wake", self._do_wake),
        ):
            r = tk.Frame(body, bg=SOFT_BG, height=32, cursor="hand2")
            r.pack(fill="x", padx=4, pady=1)
            r.pack_propagate(False)
            tk.Label(r, text=icon, bg=SOFT_BG, fg=FG,
                     font=("Segoe UI", 11)).pack(side="left", padx=10)
            tk.Label(r, text=label, bg=SOFT_BG, fg=FG,
                     font=("Segoe UI", 10, "bold")).pack(side="left")
            for w in (r, *r.winfo_children()):
                w.bind("<Button-1>", lambda _e, f=fn: f())

        # place to right of anchor row
        anchor_row.update_idletasks()
        rx = anchor_row.winfo_rootx() + anchor_row.winfo_width() + 4
        ry = anchor_row.winfo_rooty() - SHADOW_PAD
        sub.geometry(f"{total_w}x{total_h}+{rx}+{ry}")

    def _do_feed(self) -> None:
        self.state.feed()
        self.state.save()
        self.refresh()
        self._close_submenu()

    def _do_play(self) -> None:
        self.state.play()
        self.state.save()
        self.refresh()
        self._close_submenu()

    def _do_wake(self) -> None:
        self.state.wake()
        self.state.save()
        self.refresh()
        self._close_submenu()

    def _close_submenu(self) -> None:
        if self.submenu and self.submenu.winfo_exists():
            self.submenu.destroy()
        self.submenu = None

    # ---------- focus loss ----------
    def _maybe_close(self, _evt) -> None:
        if self.submenu and self.submenu.winfo_exists():
            return
        self.root.after(150, self._close_if_unfocused)

    def _close_if_unfocused(self) -> None:
        try:
            focus = self.root.focus_displayof()
        except (KeyError, tk.TclError):
            focus = None
        if focus is None:
            self.close()
