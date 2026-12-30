import customtkinter as ctk

from cybernet import theme


def _base(parent, text, command, **style):
    return ctk.CTkButton(parent, text=text, command=command, height=34,
                         corner_radius=2, font=(theme.FONT_FAMILY, 12, "bold"), **style)


def primary_button(parent, text, command=None):
    return _base(parent, text, command, fg_color=theme.ACCENT,
                 hover_color=theme.ACCENT_HOVER, text_color=theme.BG_CARD)


def danger_button(parent, text, command=None):
    return _base(parent, text, command, fg_color=theme.DANGER,
                 hover_color="#8C2E24", text_color=theme.BG_CARD)


def ghost_button(parent, text, command=None):
    return _base(parent, text, command, fg_color="transparent",
                 hover_color=theme.BG_CARD_ALT, border_width=1,
                 border_color=theme.BORDER, text_color=theme.TEXT)
