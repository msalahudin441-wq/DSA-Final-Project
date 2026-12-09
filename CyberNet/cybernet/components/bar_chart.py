"""
bar_chart.py
------------
BarChart: horizontal bars for the Algorithm Laboratory.

    chart.set_data([("Merge Sort", 18.5), ("Quick Sort", 14.2)], unit="ms")

Bars are scaled to the largest value. Resizes with the window.
"""

import tkinter as tk

from cybernet import theme

PALETTE = [theme.ACCENT, theme.PURPLE, theme.SUCCESS, theme.WARNING, "#ff8a4c"]


class BarChart(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=theme.BG_CARD, highlightthickness=0, **kwargs)
        self.data = []
        self.unit = ""
        self.bind("<Configure>", lambda e: self.refresh())

    def set_data(self, data, unit=""):
        self.data = list(data)
        self.unit = unit
        self.refresh()

    def refresh(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 40:
            return
        if not self.data:
            self.create_text(w / 2, h / 2, text="Run a benchmark to see results",
                             fill=theme.TEXT_DIM, font=theme.FONT_BODY)
            return
        label_w, value_w = 120, 90
        bar_area = max(w - label_w - value_w - 20, 40)
        biggest = max(v for _, v in self.data) or 1
        row_h = min(40, (h - 10) / len(self.data))
        for i, (name, value) in enumerate(self.data):
            y = 8 + i * row_h
            color = PALETTE[i % len(PALETTE)]
            self.create_text(label_w - 8, y + row_h / 2 - 2, text=name, anchor="e",
                             fill=theme.TEXT_MUTED, font=theme.FONT_SMALL)
            length = max(bar_area * value / biggest, 3)
            self.create_rectangle(label_w, y + 5, label_w + length, y + row_h - 9,
                                  fill=color, outline="")
            self.create_text(label_w + length + 8, y + row_h / 2 - 2, anchor="w",
                             text=f"{value:g} {self.unit}", fill=theme.TEXT,
                             font=theme.FONT_SMALL)
