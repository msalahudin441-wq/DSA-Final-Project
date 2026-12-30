from tkinter import font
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
                    font=(theme.FONT_FAMILY, -12))
    style.configure("Cyber.Treeview", bordercolor=theme.BG_CARD, lightcolor=theme.BG_CARD,
                    darkcolor=theme.BG_CARD)
    style.configure("Cyber.Treeview.Heading", background=theme.BG_CARD_ALT,
                    foreground=theme.TEXT_MUTED, relief="flat", font=(theme.FONT_FAMILY, -12))
    style.map("Cyber.Treeview", background=[("selected", theme.ACCENT_DARK)],
              foreground=[("selected", theme.BG_CARD)])
    style.map("Cyber.Treeview.Heading", background=[("active", theme.BG_CARD_ALT)])
    style.configure("Cyber.Vertical.TScrollbar", background=theme.BG_CARD_ALT,
                    troughcolor=theme.BG_CARD, borderwidth=0, arrowcolor=theme.TEXT_MUTED)
    style.configure("Cyber.Horizontal.TScrollbar", background=theme.BORDER,
                    troughcolor=theme.BG_CARD_ALT, borderwidth=0, arrowcolor=theme.TEXT_MUTED)
    _style_ready = True


class DataTable(ctk.CTkFrame):
    def __init__(self, parent, columns, height=8):
        super().__init__(parent, fg_color="transparent")
        _setup_style()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.columns = columns
        self.font = font.Font(root=self, font=(theme.FONT_FAMILY, -12))
        ids = [c[0] for c in columns]
        self.tree = ttk.Treeview(self, columns=ids, show="headings", height=height,
                                 style="Cyber.Treeview", selectmode="browse")
        for col_id, title, width in columns:
            self.tree.heading(col_id, text=title, anchor="w")
            self.tree.column(col_id, width=width, minwidth=min(70, width), anchor="w", stretch=True)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                               style="Cyber.Vertical.TScrollbar")
        self.scroll = scroll
        self.tree.configure(yscrollcommand=self.scroll_y)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview,
                                   style="Cyber.Horizontal.TScrollbar")
        self.horizontal = horizontal
        self.tree.configure(xscrollcommand=self.scroll_x)
        horizontal.grid(row=1, column=0, sticky="ew")

        for name, color in (("critical", theme.DANGER), ("high", theme.WARNING),
                            ("medium", theme.SEVERITY_COLORS["Medium"]), ("low", theme.SUCCESS),
                            ("muted", theme.TEXT_DIM)):
            self.tree.tag_configure(name, foreground=color)

    def scroll_y(self, first, last):
        self.scroll.set(first, last)
        if float(first) == 0 and float(last) == 1:
            self.scroll.grid_remove()
        else:
            self.scroll.grid()

    def scroll_x(self, first, last):
        self.horizontal.set(first, last)
        if float(first) == 0 and float(last) == 1:
            self.horizontal.grid_remove()
        else:
            self.horizontal.grid()

    def set_rows(self, rows, tags=None):
        self.tree.delete(*self.tree.get_children())
        for i, column in enumerate(self.columns):
            column_id, title, width = column
            minimum = self.font.measure(title) + 12
            for row in rows:
                cell_width = self.font.measure(str(row[i])) + 14
                minimum = max(minimum, cell_width)
            self.tree.column(column_id, minwidth=minimum, width=max(width, minimum))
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
