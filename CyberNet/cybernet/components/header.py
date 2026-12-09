"""
header.py
---------
Top bar shown above every screen: screen title, subtitle, clock and a
"SIMULATION MODE" badge.
"""

import time

import customtkinter as ctk

from cybernet import theme


class Header(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=theme.BG, height=theme.HEADER_HEIGHT,
                         corner_radius=0)
        self.grid_columnconfigure(0, weight=1)

        box = ctk.CTkFrame(self, fg_color="transparent")
        box.grid(row=0, column=0, sticky="w", padx=theme.PAD + 4, pady=(10, 0))
        self.title = ctk.CTkLabel(box, text="", font=theme.FONT_TITLE,
                                  text_color=theme.TEXT, anchor="w")
        self.title.pack(anchor="w")
        self.subtitle = ctk.CTkLabel(box, text="", font=theme.FONT_SMALL,
                                     text_color=theme.TEXT_MUTED, anchor="w")
        self.subtitle.pack(anchor="w")

        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e", padx=theme.PAD + 4)
        ctk.CTkLabel(right, text="  SIMULATION MODE  ", font=theme.FONT_SMALL,
                     text_color=theme.SUCCESS, fg_color="#0e2f2a", corner_radius=10
                     ).pack(side="left", padx=(0, 12))
        self.clock = ctk.CTkLabel(right, text="", font=theme.FONT_MONO,
                                  text_color=theme.TEXT_MUTED)
        self.clock.pack(side="left")
        self._tick()

    def set_screen(self, title, subtitle=""):
        self.title.configure(text=title)
        self.subtitle.configure(text=subtitle)

    def _tick(self):
        self.clock.configure(text=time.strftime("%a %d %b  %H:%M:%S"))
        self.after(1000, self._tick)
