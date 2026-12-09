"""
network_canvas.py
-----------------
NetworkCanvas draws a graph: devices (vertices) and links (edges).

It only DRAWS what it is told. It has no algorithms inside.
Future backend code controls it through these methods:

    canvas.set_graph(devices, links)        give it the data
    canvas.set_path([1, 5, 7])              highlight a route (list of device ids)
    canvas.set_highlight_links({(1, 2)})    highlight specific edges
    canvas.set_selected(device_id)          ring around one device
    canvas.refresh()                        redraw after you changed device.state
    canvas.animate_packet(path, on_done)    small dot travelling along a path

Callbacks (set them from a screen):
    canvas.on_node_click   = lambda device: ...
    canvas.on_node_moved   = lambda device: ...    (only if draggable=True)
    canvas.on_edge_click   = lambda link: ...

Node positions are stored as fractions (0..1), so the drawing scales
automatically when the window is resized.
"""

import math
import tkinter as tk

from cybernet import theme

NODE_RADIUS = 20


class NetworkCanvas(tk.Canvas):
    def __init__(self, parent, draggable=False, show_delays=True, **kwargs):
        super().__init__(parent, bg=theme.BG_CANVAS, highlightthickness=1,
                         highlightbackground=theme.BORDER, **kwargs)
        self.devices = []
        self.links = []
        self.path = []
        self.highlight_links = set()
        self.selected_id = None
        self.draggable = draggable
        self.show_delays = show_delays

        self.on_node_click = None
        self.on_node_moved = None
        self.on_edge_click = None

        self._drag_id = None
        self._moved = False
        self._packet_job = None

        self.bind("<Configure>", lambda e: self.refresh())
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def set_graph(self, devices, links):
        self.devices = devices
        self.links = links
        self.refresh()

    def set_path(self, path):
        self.path = list(path or [])
        self.refresh()

    def set_highlight_links(self, pairs):
        self.highlight_links = {frozenset(p) for p in (pairs or [])}
        self.refresh()

    def set_selected(self, device_id):
        self.selected_id = device_id
        self.refresh()

    def clear_highlights(self):
        self.path = []
        self.highlight_links = set()
        self.selected_id = None
        self.refresh()

    def refresh(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return
        self._draw_grid(w, h)
        by_id = {d.device_id: d for d in self.devices}
        path_pairs = {frozenset(p) for p in zip(self.path, self.path[1:])}

        for link in self.links:
            a, b = by_id.get(link.source), by_id.get(link.target)
            if a and b:
                self._draw_link(link, a, b, path_pairs, w, h)
        for d in self.devices:
            self._draw_device(d, w, h)

    def animate_packet(self, path, on_done=None, step_ms=25, steps_per_edge=18):
        """Moves a small glowing dot along the path. Purely visual."""
        self.stop_animation()
        by_id = {d.device_id: d for d in self.devices}
        points = [by_id[i] for i in path if i in by_id]
        if len(points) < 2:
            if on_done:
                on_done()
            return
        state = {"edge": 0, "t": 0}

        def tick():
            w, h = self.winfo_width(), self.winfo_height()
            self.delete("packet")
            a, b = points[state["edge"]], points[state["edge"] + 1]
            t = state["t"] / steps_per_edge
            x = (a.x + (b.x - a.x) * t) * w
            y = (a.y + (b.y - a.y) * t) * h
            self.create_oval(x - 8, y - 8, x + 8, y + 8, fill="", outline=theme.ACCENT,
                             tags="packet")
            self.create_oval(x - 4, y - 4, x + 4, y + 4, fill=theme.ACCENT,
                             outline="", tags="packet")
            state["t"] += 1
            if state["t"] > steps_per_edge:
                state["t"] = 0
                state["edge"] += 1
            if state["edge"] >= len(points) - 1:
                self.delete("packet")
                self._packet_job = None
                if on_done:
                    on_done()
                return
            self._packet_job = self.after(step_ms, tick)

        tick()

    def stop_animation(self):
        if self._packet_job:
            self.after_cancel(self._packet_job)
            self._packet_job = None
        self.delete("packet")

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------
    def _draw_grid(self, w, h):
        step = 40
        for x in range(0, w, step):
            self.create_line(x, 0, x, h, fill="#0e1528")
        for y in range(0, h, step):
            self.create_line(0, y, w, y, fill="#0e1528")

    def _draw_link(self, link, a, b, path_pairs, w, h):
        x1, y1, x2, y2 = a.x * w, a.y * h, b.x * w, b.y * h
        pair = frozenset((link.source, link.target))
        color, width, dash = "#2a3658", 2, ()
        if link.blocked:
            color, dash = theme.DANGER, (6, 4)
        if a.state == "isolated" or b.state == "isolated":
            color, dash = "#3a4260", (3, 5)
        if pair in self.highlight_links:
            color, width, dash = theme.WARNING, 3, ()
        if pair in path_pairs:
            color, width, dash = theme.ACCENT, 4, ()
        self.create_line(x1, y1, x2, y2, fill=color, width=width, dash=dash)
        if self.show_delays:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.create_text(mx, my - 9, text=f"{link.delay}ms", fill=theme.TEXT_DIM,
                             font=(theme.FONT_FAMILY, 8))

    def _draw_device(self, d, w, h):
        x, y = d.x * w, d.y * h
        color = theme.STATE_COLORS.get(d.state, theme.SUCCESS)
        r = NODE_RADIUS
        if d.state == "infected":   # soft outer glow
            self.create_oval(x - r - 8, y - r - 8, x + r + 8, y + r + 8,
                             outline=theme.DANGER, width=1, dash=(2, 3))
        if d.device_id in self.path:
            self.create_oval(x - r - 5, y - r - 5, x + r + 5, y + r + 5,
                             outline=theme.ACCENT, width=2)
        if d.device_id == self.selected_id:
            self.create_oval(x - r - 7, y - r - 7, x + r + 7, y + r + 7,
                             outline=theme.PURPLE, width=2)
        self.create_oval(x - r, y - r, x + r, y + r, fill="#0f1830", outline=color, width=3)
        self.create_text(x, y, text=theme.DEVICE_SYMBOLS.get(d.device_type, "??"),
                         fill=color, font=(theme.FONT_FAMILY, 10, "bold"))
        self.create_text(x, y + r + 12, text=d.name, fill=theme.TEXT_MUTED,
                         font=(theme.FONT_FAMILY, 9))

    # ------------------------------------------------------------------
    # Mouse handling
    # ------------------------------------------------------------------
    def _device_at(self, px, py):
        w, h = self.winfo_width(), self.winfo_height()
        for d in reversed(self.devices):
            if math.hypot(px - d.x * w, py - d.y * h) <= NODE_RADIUS + 4:
                return d
        return None

    def _link_at(self, px, py):
        w, h = self.winfo_width(), self.winfo_height()
        by_id = {d.device_id: d for d in self.devices}
        for link in self.links:
            a, b = by_id.get(link.source), by_id.get(link.target)
            if not (a and b):
                continue
            x1, y1, x2, y2 = a.x * w, a.y * h, b.x * w, b.y * h
            length = math.hypot(x2 - x1, y2 - y1) or 1
            t = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / length ** 2))
            if math.hypot(px - (x1 + t * (x2 - x1)), py - (y1 + t * (y2 - y1))) < 6:
                return link
        return None

    def _on_press(self, event):
        device = self._device_at(event.x, event.y)
        self._moved = False
        if device:
            self._drag_id = device.device_id if self.draggable else None
            if self.on_node_click:
                self.on_node_click(device)
            return
        link = self._link_at(event.x, event.y)
        if link and self.on_edge_click:
            self.on_edge_click(link)

    def _on_drag(self, event):
        if self._drag_id is None:
            return
        w, h = self.winfo_width(), self.winfo_height()
        for d in self.devices:
            if d.device_id == self._drag_id:
                d.x = min(0.97, max(0.03, event.x / w))
                d.y = min(0.95, max(0.05, event.y / h))
        self._moved = True
        self.refresh()

    def _on_release(self, event):
        if self._drag_id is not None and self._moved and self.on_node_moved:
            for d in self.devices:
                if d.device_id == self._drag_id:
                    self.on_node_moved(d)
        self._drag_id = None
