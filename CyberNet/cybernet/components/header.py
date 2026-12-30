import time
import customtkinter as ctk
from cybernet import theme


class Header(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=theme.BG, corner_radius=0)
        self.grid_columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self, text="", font=theme.FONT_TITLE, text_color=theme.TEXT,
                                  anchor="w")
        self.title.grid(row=0, column=0, sticky="w", padx=theme.PAD, pady=(15, 0))
        self.subtitle = ctk.CTkLabel(self, text="", font=theme.FONT_BODY, height=22,
                                     text_color=theme.TEXT_MUTED, anchor="w")
        self.subtitle.grid(row=1, column=0, sticky="w", padx=theme.PAD)
        self.index = ctk.CTkLabel(self, text="", font=theme.LABEL, text_color=theme.ACCENT_DARK)
        self.index.grid(row=0, column=1, sticky="se", padx=theme.PAD)
        self.clock = ctk.CTkLabel(self, text="", font=theme.FONT_MONO, height=22,
                                  text_color=theme.TEXT_MUTED)
        self.clock.grid(row=1, column=1, sticky="e", padx=theme.PAD)
        ctk.CTkFrame(self, height=2, fg_color=theme.TEXT).grid(row=2, column=0, columnspan=2,
                                                              padx=theme.PAD, sticky="ew", pady=(13, 14))
        self._tick()

    def set_screen(self, title, subtitle, number):
        self.title.configure(text=title)
        self.subtitle.configure(text=subtitle)
        self.index.configure(text=f"VIRTUAL NETWORK     /     {number:02} OF 07")

    def _tick(self):
        self.clock.configure(text=time.strftime("%d %b %Y   %H:%M:%S").upper())
        self.after(1000, self._tick)
