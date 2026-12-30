import tkinter as tk

from cybernet import theme

R = 18


class TreeCanvas(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=theme.BG_CANVAS, highlightthickness=1,
                         highlightbackground=theme.BORDER, **kwargs)
        self.root_node = None
        self.positions = {}
        self.highlighted = set()
        self.bind("<Configure>", lambda e: self.refresh())

    def set_tree(self, root):
        self.root_node = root
        self.xview_moveto(0)
        self.yview_moveto(0)
        self.highlighted = set()
        self.refresh()

    def highlight(self, values):
        self.highlighted = set(values)
        self.refresh()
        if len(values) == 1 and values[0] in self.positions:
            x, y = self.positions[values[0]]
            self.xview_moveto((x - self.winfo_width() / 2) / self.full_width)
            self.yview_moveto((y - self.winfo_height() / 2) / self.full_height)

    def refresh(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return
        if not self.root_node:
            self.create_text(w / 2, h / 2, text="Tree is empty", fill=theme.TEXT_DIM,
                             font=theme.FONT_BODY)
            return
        nodes = []
        stack = []
        node = self.root_node
        depth = 0
        while node is not None or stack:
            while node is not None:
                stack.append((node, depth))
                node = node["left"]
                depth += 1

            node, depth = stack.pop()
            nodes.append((node, depth))
            node = node["right"]
            depth += 1

        spacing = min(100, max(44, (w - 72) / max(1, len(nodes) - 1)))
        width = max(w, (len(nodes) - 1) * spacing + 72)
        x = (width - (len(nodes) - 1) * spacing) / 2
        positions = {}
        height = h
        for node, depth in nodes:
            y = 36 + depth * 76
            height = max(height, y + 38)
            positions[node["value"]] = (x, y)
            x += spacing
        self.positions = positions
        self.full_width = width
        self.full_height = height
        self.configure(scrollregion=(0, 0, width, height))

        for node, depth in nodes:
            x, y = positions[node["value"]]
            for child in (node["left"], node["right"]):
                if child is not None:
                    cx, cy = positions[child["value"]]
                    self.create_line(x, y, cx, cy, fill=theme.LINE, width=2)

        for node, depth in nodes:
            x, y = positions[node["value"]]
            self._draw(node, x, y)

    def _draw(self, node, x, y):
        color = node.get("color")
        if color == "red":
            fill, outline, txt = theme.DANGER, theme.DANGER, theme.BG_CARD
        elif color == "black":
            fill, outline, txt = theme.TEXT, theme.TEXT, theme.BG_CARD
        else:
            fill, outline, txt = theme.BG_CARD, theme.ACCENT, theme.ACCENT
        if node["value"] in self.highlighted:
            self.create_oval(x - R - 5, y - R - 5, x + R + 5, y + R + 5, outline=theme.WARNING, width=2)
        self.create_oval(x - R, y - R, x + R, y + R, fill=fill, outline=outline, width=3)
        self.create_text(x, y, text=str(node["value"]), fill=txt,
                         font=(theme.FONT_FAMILY, 10, "bold"))
