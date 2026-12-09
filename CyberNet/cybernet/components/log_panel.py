"""
log_panel.py
------------
LogPanel: a read-only console-style box.

    log = LogPanel(parent)
    log.write("Infection started", "danger")     # levels: info, success, warning, danger
    log.clear()
"""

import time
import tkinter as tk

import customtkinter as ctk

from cybernet import theme

_LEVEL_COLORS = {
    "info": theme.TEXT_MUTED,
    "success": theme.SUCCESS,
    "warning": theme.WARNING,
    "danger": theme.DANGER,
    "accent": theme.ACCENT,
}


class LogPanel(ctk.CTkFrame):
    def __init__(self, parent, height=140):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.text = ctk.CTkTextbox(self, height=height, fg_color=theme.BG_CANVAS,
                                   text_color=theme.TEXT, font=theme.FONT_MONO,
                                   border_width=1, border_color=theme.BORDER,
                                   corner_radius=8, wrap="word")
        self.text.grid(row=0, column=0, sticky="nsew")
        for level, color in _LEVEL_COLORS.items():
            self.text._textbox.tag_config(level, foreground=color)
        self.text.configure(state="disabled")

    def write(self, message, level="info"):
        stamp = time.strftime("%H:%M:%S")
        self.text.configure(state="normal")
        self.text._textbox.insert("end", f"[{stamp}] {message}\n", level)
        self.text.configure(state="disabled")
        self.text.see("end")

    def clear(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")
