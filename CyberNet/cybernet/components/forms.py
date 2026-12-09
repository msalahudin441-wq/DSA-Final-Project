"""
forms.py
--------
Small labelled input widgets.

    field = LabeledEntry(parent, "Device name", placeholder="PC-1")
    field.get()  /  field.set("text")  /  field.clear()

    combo = LabeledCombo(parent, "Device type", ["Computer", "Server"])
    combo.get()  /  combo.set("Server")  /  combo.set_values([...])
"""

import customtkinter as ctk

from cybernet import theme


class LabeledEntry(ctk.CTkFrame):
    def __init__(self, parent, label, placeholder="", **kwargs):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=label, font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w").pack(fill="x")
        self.entry = ctk.CTkEntry(self, placeholder_text=placeholder, height=34,
                                  fg_color=theme.BG_CARD_ALT, border_color=theme.BORDER,
                                  text_color=theme.TEXT, font=theme.FONT_BODY, **kwargs)
        self.entry.pack(fill="x", pady=(2, 0))

    def get(self):
        return self.entry.get().strip()

    def set(self, text):
        self.clear()
        self.entry.insert(0, text)

    def clear(self):
        self.entry.delete(0, "end")


class LabeledCombo(ctk.CTkFrame):
    def __init__(self, parent, label, values, command=None):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=label, font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w").pack(fill="x")
        self.combo = ctk.CTkComboBox(self, values=list(values), height=34, command=command,
                                     fg_color=theme.BG_CARD_ALT, border_color=theme.BORDER,
                                     button_color=theme.BORDER,
                                     button_hover_color=theme.ACCENT_DARK,
                                     dropdown_fg_color=theme.BG_CARD_ALT,
                                     text_color=theme.TEXT, font=theme.FONT_BODY,
                                     state="readonly")
        self.combo.pack(fill="x", pady=(2, 0))
        if values:
            self.combo.set(values[0])

    def get(self):
        return self.combo.get()

    def set(self, value):
        self.combo.set(value)

    def set_values(self, values):
        self.combo.configure(values=list(values))
        if values:
            self.combo.set(values[0])
