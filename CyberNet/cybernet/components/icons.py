"""
icons.py
--------
Draws the sidebar icons and the logo with Pillow, so the project needs
no external image files. Each icon is drawn big (128 px) and shrunk by
CustomTkinter, which keeps the edges smooth.
"""

import customtkinter as ctk
from PIL import Image, ImageDraw

from cybernet import theme

S = 128          # drawing size
W = 9            # line width


def _new():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _dashboard(d, c):
    for x, y in ((16, 16), (72, 16), (16, 72), (72, 72)):
        d.rounded_rectangle((x, y, x + 40, y + 40), radius=8, outline=c, width=W)


def _network(d, c):
    pts = [(64, 24), (22, 98), (106, 98)]
    d.line([pts[0], pts[1], pts[2], pts[0]], fill=c, width=W - 2)
    for x, y in pts:
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=c)


def _threat(d, c):
    d.polygon([(64, 14), (118, 108), (10, 108)], outline=c, width=W)
    d.line([(64, 48), (64, 76)], fill=c, width=W)
    d.ellipse((58, 88, 70, 100), fill=c)


def _shield(d, c):
    d.polygon([(64, 12), (108, 28), (104, 72), (64, 116), (24, 72), (20, 28)],
              outline=c, width=W)
    d.line([(44, 62), (60, 80), (86, 46)], fill=c, width=W)


def _route(d, c):
    d.ellipse((12, 80, 40, 108), outline=c, width=W - 2)
    d.ellipse((88, 20, 116, 48), outline=c, width=W - 2)
    d.line([(40, 94), (70, 94), (70, 34), (88, 34)], fill=c, width=W - 2)


def _bell(d, c):
    d.pieslice((22, 18, 106, 102), 180, 360, outline=c, width=W)
    d.line([(22, 60), (22, 96), (106, 96), (106, 60)], fill=c, width=W)
    d.ellipse((54, 100, 74, 120), fill=c)


def _flask(d, c):
    d.line([(48, 14), (48, 52), (16, 108), (112, 108), (80, 52), (80, 14)],
           fill=c, width=W)
    d.line([(40, 14), (88, 14)], fill=c, width=W)
    d.line([(34, 82), (94, 82)], fill=c, width=W - 3)


_DRAWERS = {
    "dashboard": _dashboard, "network": _network, "threat": _threat,
    "shield": _shield, "route": _route, "bell": _bell, "flask": _flask,
}


def make_icon(name, color=theme.TEXT_MUTED, size=22):
    """Return a CTkImage for the given icon name."""
    img, d = _new()
    _DRAWERS[name](d, color)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))


def make_logo(size=36):
    """Shield + node logo used in the sidebar."""
    img, d = _new()
    d.polygon([(64, 8), (112, 26), (108, 76), (64, 120), (20, 76), (16, 26)],
              fill=theme.ACCENT_DARK, outline=theme.ACCENT, width=7)
    pts = [(64, 40), (42, 84), (86, 84)]
    d.line([pts[0], pts[1], pts[2], pts[0]], fill=theme.ACCENT, width=6)
    for x, y in pts:
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=theme.ACCENT)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
