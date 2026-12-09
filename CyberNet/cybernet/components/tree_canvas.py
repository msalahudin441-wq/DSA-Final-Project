"""
tree_canvas.py
--------------
TreeCanvas draws a binary tree (BST or Red-Black tree).

The tree is given as nested dictionaries (this is the format the backend
returns, see BackendService.build_bst):

    {"value": 50, "color": None,
     "left":  {"value": 30, "left": None, "right": None, "color": None},
     "right": {...}}

For a Red-Black tree set "color" to "red" or "black".

    canvas.set_tree(root_dict)
    canvas.highlight([20, 30, 35])      # highlights these values (e.g. a traversal step)
"""

import tkinter as tk

from cybernet import theme

R = 18


class TreeCanvas(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=theme.BG_CANVAS, highlightthickness=1,
                         highlightbackground=theme.BORDER, **kwargs)
        self.root_node = None
        self.highlighted = set()
        self.bind("<Configure>", lambda e: self.refresh())

    def set_tree(self, root):
        self.root_node = root
        self.highlighted = set()
        self.refresh()

    def highlight(self, values):
        self.highlighted = set(values)
        self.refresh()

    def refresh(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return
        if not self.root_node:
            self.create_text(w / 2, h / 2, text="Tree is empty", fill=theme.TEXT_DIM,
                             font=theme.FONT_BODY)
            return
        depth = self._depth(self.root_node)
        level_h = (h - 60) / max(depth - 1, 1) if depth > 1 else 0
        level_h = min(level_h, 90)
        self._draw(self.root_node, w / 2, 36, w / 4, level_h)

    def _depth(self, node):
        if not node:
            return 0
        return 1 + max(self._depth(node.get("left")), self._depth(node.get("right")))

    def _draw(self, node, x, y, dx, level_h):
        for side, sign in (("left", -1), ("right", 1)):
            child = node.get(side)
            if child:
                cx, cy = x + sign * dx, y + level_h
                self.create_line(x, y, cx, cy, fill="#2a3658", width=2)
                self._draw(child, cx, cy, dx / 2, level_h)

        color = node.get("color")
        if color == "red":
            fill, outline, txt = "#3b1220", theme.DANGER, theme.DANGER
        elif color == "black":
            fill, outline, txt = "#05070d", theme.TEXT_MUTED, theme.TEXT
        else:
            fill, outline, txt = "#0f1830", theme.ACCENT, theme.ACCENT
        if node["value"] in self.highlighted:
            outline, txt = theme.WARNING, theme.WARNING
        self.create_oval(x - R, y - R, x + R, y + R, fill=fill, outline=outline, width=3)
        self.create_text(x, y, text=str(node["value"]), fill=txt,
                         font=(theme.FONT_FAMILY, 10, "bold"))
