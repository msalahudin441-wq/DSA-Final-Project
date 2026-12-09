"""
cards.py
--------
Card      : a rounded panel with an optional title. Put widgets in card.body
StatCard  : a number tile used on the dashboard
"""

import customtkinter as ctk

from cybernet import theme


class Card(ctk.CTkFrame):
    def __init__(self, parent, title=None, **kwargs):
        super().__init__(parent, fg_color=theme.BG_CARD, corner_radius=theme.RADIUS,
                         border_width=1, border_color=theme.BORDER, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        row = 0
        if title:
            ctk.CTkLabel(self, text=title, font=theme.FONT_SUBHEADING,
                         text_color=theme.TEXT, anchor="w"
                         ).grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
            row = 1
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=row, column=0, sticky="nsew", padx=12, pady=(4, 12))
        self.grid_rowconfigure(row, weight=1)
        self.body.grid_columnconfigure(0, weight=1)


class StatCard(ctk.CTkFrame):
    """Big number with a label and a coloured accent bar."""

    def __init__(self, parent, label, value, color=theme.ACCENT):
        super().__init__(parent, fg_color=theme.BG_CARD, corner_radius=theme.RADIUS,
                         border_width=1, border_color=theme.BORDER)
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkFrame(self, height=3, fg_color=color, corner_radius=2
                     ).grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 0))
        self.value_label = ctk.CTkLabel(self, text=str(value), font=theme.FONT_BIG_NUMBER,
                                        text_color=color, anchor="w")
        self.value_label.grid(row=1, column=0, sticky="ew", padx=16, pady=(6, 0))
        ctk.CTkLabel(self, text=label, font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w"
                     ).grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))

    def set_value(self, value):
        self.value_label.configure(text=str(value))
