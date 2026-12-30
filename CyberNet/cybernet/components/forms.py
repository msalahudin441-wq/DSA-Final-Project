import customtkinter as ctk

from cybernet import theme


class LabeledEntry(ctk.CTkFrame):
    def __init__(self, parent, label, placeholder="", **kwargs):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=label, font=theme.FONT_SMALL, height=20,
                     text_color=theme.TEXT_MUTED, anchor="w").pack(fill="x")
        self.entry = ctk.CTkEntry(self, placeholder_text=placeholder, height=34, corner_radius=2, border_width=1,
                                  fg_color=theme.BG_CARD_ALT, border_color=theme.BORDER,
                                  placeholder_text_color=theme.TEXT_DIM, text_color=theme.TEXT, font=theme.FONT_BODY, **kwargs)
        self.entry.pack(fill="x", pady=(2, 0))

    def get(self):
        return self.entry.get().strip()

    def set(self, text):
        self.clear()
        self.entry.insert(0, text)

    def clear(self):
        if self.entry.get():
            self.entry.delete(0, "end")


class LabeledCombo(ctk.CTkFrame):
    def __init__(self, parent, label, values, command=None):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=label, font=theme.FONT_SMALL, height=20,
                     text_color=theme.TEXT_MUTED, anchor="w").pack(fill="x")
        self.combo = ctk.CTkComboBox(self, values=list(values), height=34, corner_radius=2, border_width=1, command=command,
                                     fg_color=theme.BG_CARD_ALT, border_color=theme.BORDER,
                                     button_color=theme.BORDER,
                                     button_hover_color=theme.WASH, dropdown_hover_color=theme.WASH, dropdown_text_color=theme.TEXT,
                                     dropdown_fg_color=theme.BG_CARD_ALT,
                                     text_color=theme.TEXT, font=theme.FONT_BODY,
                                     state="readonly")
        self.combo.pack(fill="x", pady=(2, 0))
        if values:
            self.combo.set(values[0])
        else:
            self.combo.set("")

    def get(self):
        return self.combo.get()

    def set(self, value):
        self.combo.set(value)

    def set_values(self, values):
        current = self.get()
        self.combo.configure(values=list(values))
        if not values:
            self.combo.set("")
        elif current in values:
            self.combo.set(current)
        else:
            self.combo.set(values[0])
