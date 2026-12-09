"""
tables.py
---------
DataTable: a dark-styled table (ttk.Treeview) with a scrollbar.

    table = DataTable(parent, columns=[("id", "ID", 50), ("name", "Name", 150)])
    table.set_rows([(1, "Router"), (2, "PC")])
    table.set_rows(rows, tags=["critical", "low"])   # optional row colours
    table.on_select(callback)       # callback(row_values_tuple)
    table.selected()                # -> row values or None
"""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

from cybernet import theme

_style_ready = False


def _setup_style():
    global _style_ready
    if _style_ready:
        return
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Cyber.Treeview", background=theme.BG_CARD, fieldbackground=theme.BG_CARD,
                    foreground=theme.TEXT, rowheight=28, borderwidth=0,
                    font=theme.FONT_SMALL)
    style.configure("Cyber.Treeview", bordercolor=theme.BG_CARD, lightcolor=theme.BG_CARD,
                    darkcolor=theme.BG_CARD)
    style.configure("Cyber.Treeview.Heading", background=theme.BG_CARD_ALT,
                    foreground=theme.TEXT_MUTED, relief="flat", font=theme.FONT_SMALL)
    style.map("Cyber.Treeview", background=[("selected", theme.ACCENT_DARK)],
              foreground=[("selected", theme.ACCENT)])
    style.map("Cyber.Treeview.Heading", background=[("active", theme.BG_CARD_ALT)])
    style.configure("Cyber.Vertical.TScrollbar", background=theme.BG_CARD_ALT,
                    troughcolor=theme.BG_CARD, borderwidth=0, arrowcolor=theme.TEXT_MUTED)
    _style_ready = True


class DataTable(ctk.CTkFrame):
    def __init__(self, parent, columns, height=8):
        super().__init__(parent, fg_color="transparent")
        _setup_style()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        ids = [c[0] for c in columns]
        self.tree = ttk.Treeview(self, columns=ids, show="headings", height=height,
                                 style="Cyber.Treeview", selectmode="browse")
        for col_id, title, width in columns:
            self.tree.heading(col_id, text=title, anchor="w")
            self.tree.column(col_id, width=width, minwidth=40, anchor="w", stretch=True)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                               style="Cyber.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        for name, color in (("critical", theme.DANGER), ("high", "#ff8a4c"),
                            ("medium", theme.WARNING), ("low", theme.SUCCESS),
                            ("muted", theme.TEXT_DIM)):
            self.tree.tag_configure(name, foreground=color)

    def set_rows(self, rows, tags=None):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = (tags[i],) if tags and tags[i] else ()
            self.tree.insert("", "end", values=row, tags=tag)

    def on_select(self, callback):
        self.tree.bind("<<TreeviewSelect>>",
                       lambda e: callback(self.selected()))

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0], "values")
