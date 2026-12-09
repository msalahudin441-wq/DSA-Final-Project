"""
buttons.py
----------
Three ready-made button styles so every screen looks the same.

    primary_button(parent, "Run", command)   cyan, main action
    danger_button(parent, "Isolate", command)  red, destructive action
    ghost_button(parent, "Reset", command)   outlined, secondary action
"""

import customtkinter as ctk

from cybernet import theme


def _base(parent, text, command, **style):
    return ctk.CTkButton(parent, text=text, command=command, height=34,
                         corner_radius=8, font=theme.FONT_BODY, **style)


def primary_button(parent, text, command=None):
    return _base(parent, text, command, fg_color=theme.ACCENT,
                 hover_color=theme.ACCENT_HOVER, text_color="#04141c")


def danger_button(parent, text, command=None):
    return _base(parent, text, command, fg_color=theme.DANGER,
                 hover_color="#ff6f88", text_color="#1a0509")


def ghost_button(parent, text, command=None):
    return _base(parent, text, command, fg_color="transparent",
                 hover_color=theme.BG_CARD_ALT, border_width=1,
                 border_color=theme.BORDER, text_color=theme.TEXT)
