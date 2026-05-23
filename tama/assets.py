"""Procedural pixel-art mascot — original wide-body orange creature."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

ORANGE       = (217, 119, 87, 255)
ORANGE_DARK  = (160,  78,  56, 255)
BLACK        = (20,  20,  20, 255)
TRANSPARENT  = (0, 0, 0, 0)

FRAME_WALK_A = [
    "................",
    "................",
    "...OOOOOOOOOO...",
    "..OOOOOOOOOOOO..",
    ".OOXOOOOOOOOXOO.",
    ".OOXOOOOOOOOXOO.",
    ".OOOOOXXXXOOOOO.",
    ".OOOOOOOOOOOOOO.",
    ".OOOOOOOOOOOOOO.",
    ".DD..DD..DD..DD.",
    "DD....DD....DD..",
    "................",
]

FRAME_WALK_B = [
    "................",
    "................",
    "...OOOOOOOOOO...",
    "..OOOOOOOOOOOO..",
    ".OOXOOOOOOOOXOO.",
    ".OOXOOOOOOOOXOO.",
    ".OOOOOXXXXOOOOO.",
    ".OOOOOOOOOOOOOO.",
    ".OOOOOOOOOOOOOO.",
    "..DD..DD..DD..DD",
    "...DD....DD....D",
    "................",
]

FRAME_SLEEP = [
    "................",
    "................",
    "................",
    "................",
    "...OOOOOOOOOO...",
    "..OOOOOOOOOOOO..",
    ".OO-OOOOOOOO-OO.",
    ".OOOOOOOOOOOOOO.",
    ".OOOOOOzzzOOOOO.",
    ".OOOOOOOOOOOOOO.",
    ".DDDDDDDDDDDDDD.",
    "................",
]

_PALETTE = {
    ".": TRANSPARENT,
    "O": ORANGE,
    "D": ORANGE_DARK,
    "X": BLACK,
    "-": ORANGE_DARK,
    "z": (255, 255, 255, 255),
}


def _render(rows: list[str], scale: int = 4, flip: bool = False) -> Image.Image:
    h, w = len(rows), len(rows[0])
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px[x, y] = _PALETTE.get(ch, TRANSPARENT)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img.resize((w * scale, h * scale), Image.NEAREST)


def make_frames(scale: int = 4) -> dict[str, Image.Image]:
    return {
        "walk_a":   _render(FRAME_WALK_A, scale),
        "walk_b":   _render(FRAME_WALK_B, scale),
        "sleep":    _render(FRAME_SLEEP, scale),
    }


def make_icon(scale: int = 2) -> Image.Image:
    return _render(FRAME_WALK_A, scale=scale)


def make_rounded_panel(width: int, height: int, radius: int = 14,
                       fill=(31, 32, 36, 255),
                       border=(58, 59, 64, 255),
                       border_w: int = 1) -> Image.Image:
    pad = 10
    W, H = width + pad * 2, height + pad * 2
    img = Image.new("RGBA", (W, H), TRANSPARENT)

    shadow = Image.new("RGBA", (W, H), TRANSPARENT)
    ImageDraw.Draw(shadow).rounded_rectangle(
        (pad, pad + 3, pad + width, pad + height + 3),
        radius=radius, fill=(0, 0, 0, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(radius=6)))

    ImageDraw.Draw(img).rounded_rectangle(
        (pad, pad, pad + width, pad + height),
        radius=radius, fill=fill, outline=border, width=border_w)
    return img
