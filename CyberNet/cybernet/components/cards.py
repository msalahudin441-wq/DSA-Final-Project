import customtkinter as ctk
from cybernet import theme


class Card(ctk.CTkFrame):
    def __init__(self, parent, title=None, **kwargs):
        super().__init__(parent, fg_color=theme.BG_CARD, corner_radius=theme.RADIUS,
                         border_width=1, border_color=theme.BORDER, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        row = 0
        if title:
            self.heading = ctk.CTkFrame(self, fg_color="transparent")
            self.heading.grid(row=0, column=0, sticky="ew", padx=15, pady=(9, 3))
            self.title = ctk.CTkLabel(self.heading, text=title, font=theme.FONT_SUBHEADING,
                                      text_color=theme.TEXT, anchor="w")
            self.title.pack(side="left")
            row = 1
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=row, column=0, sticky="nsew", padx=14, pady=(5, 13))
        self.grid_rowconfigure(row, weight=1)
        self.body.grid_columnconfigure(0, weight=1)


class StatCard(ctk.CTkFrame):
    def __init__(self, parent, label, value, color=theme.TEXT):
        super().__init__(parent, fg_color="transparent", corner_radius=0)
        self.grid_columnconfigure(0, weight=1)
        self.value_label = ctk.CTkLabel(self, text=str(value), font=theme.FONT_BIG_NUMBER,
                                        text_color=color, anchor="w", height=37)
        self.value_label.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self, text=label.upper(), font=theme.LABEL, text_color=theme.TEXT_MUTED,
                     height=20).grid(row=1, column=0, sticky="w")
        ctk.CTkFrame(self, width=1, fg_color=theme.BORDER, height=44).grid(
            row=0, column=1, rowspan=2, sticky="ns", pady=5)

    def set_value(self, value):
        self.value_label.configure(text=str(value))
