from dataclasses import replace
import math
import tkinter as tk

from cybernet import theme
from .device_icons import device_icon
from PIL import Image, ImageDraw, ImageTk
from random import Random

NODE_RADIUS = 25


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

        self.placement = None
        self.on_place = None
        self.images = {}
        self.paper = None
        self.paper_size = None
        self._drag_id = None
        self._moved = False
        self._packet_job = None

        self.bind("<Configure>", lambda e: self.refresh())
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Motion>", self._hover)
        self.bind("<Leave>", lambda event: self.delete("preview"))

    # Public API
    def set_graph(self, devices, links):
        self.devices = devices
        if self.draggable:
            self.devices = []
            for device in devices:
                self.devices.append(replace(device))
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
        if not self.devices:
            self._empty(w, h)
            return
        by_id = {d.device_id: d for d in self.devices}
        path_pairs = {frozenset(p) for p in zip(self.path, self.path[1:])}

        for link in self.links:
            a, b = by_id.get(link.source), by_id.get(link.target)
            if a and b:
                self._draw_link(link, a, b, path_pairs, w, h)
        for d in self.devices:
            self._draw_device(d, w, h)

    def animate_packet(self, path, on_done=None, step_ms=25, steps_per_edge=18):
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
            self.create_rectangle(x - 9, y - 7, x + 9, y + 7, fill=theme.ACCENT,
                                  outline=theme.BG_CARD, width=2, tags="packet")
            self.create_line(x - 7, y - 5, x, y + 1, x + 7, y - 5,
                             fill=theme.BG_CARD, tags="packet")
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

    def icon(self, kind, color, size):
        key = (kind, color, size)
        if key not in self.images:
            self.images[key] = device_icon(self, kind, color, size)
        return self.images[key]

    def _draw_grid(self, w, h):
        if self.paper_size != (w, h):
            image = Image.new("RGB", (w, h), theme.BG_CANVAS)
            draw = ImageDraw.Draw(image)
            rng = Random(9)
            for i in range(w * h // 48):
                draw.point((rng.randrange(w), rng.randrange(h)), "#EBE9DF")
            for x in range(14, w, 22):
                for y in range(14, h, 22):
                    draw.point((x, y), "#B6C1B9")
                    draw.point((x + 1, y), "#CDD3C9")
            for x in (14, w - 15):
                for y in (14, h - 15):
                    draw.line((x - 5, y, x + 5, y), fill="#8A9A91")
                    draw.line((x, y - 5, x, y + 5), fill="#8A9A91")
            self.paper_size = (w, h)
            self.paper = ImageTk.PhotoImage(image, master=self)
        self.create_image(0, 0, anchor="nw", image=self.paper)

    def _empty(self, w, h):
        x = w / 2
        y = h / 2 - 35
        size = min(92, h // 4, w // 6)
        self.create_line(x - size * 1.45, y, x + size * 1.45, y,
                         dash=(3, 4), fill=theme.TEXT_MUTED, width=2)
        for offset, kind in [(-1.55, "Server"), (0, "Computer"), (1.55, "Router")]:
            color = theme.ACCENT_DARK
            scale = int(size * 0.70)
            if offset == 0:
                color = theme.ACCENT
                scale = size
            self.create_image(x + offset * size, y, image=self.icon(kind, color, scale))
        if self.draggable:
            title = "Drop a device here"
            text = "Drag an icon from the tray above or use the form."
        else:
            title = "No devices yet"
            text = "Start in Network Builder to draw your network."
        self.create_text(x, y + size / 2 + 32, text=title, fill=theme.TEXT,
                         font=(theme.SERIF, -26, "bold"))
        self.create_text(x, y + size / 2 + 60, text=text, fill=theme.TEXT_MUTED,
                         font=(theme.FONT_FAMILY, -13), width=w - 44, justify="center")

    def _draw_link(self, link, a, b, path_pairs, w, h):
        x1, y1, x2, y2 = a.x * w, a.y * h, b.x * w, b.y * h
        pair = frozenset((link.source, link.target))
        color, width, dash = theme.LINE, 2, ()
        if link.blocked:
            color, width, dash = theme.BLOCKED, 3, (8, 5)
        elif a.state == "isolated" or b.state == "isolated":
            color, dash = theme.ISOLATED, (2, 6)
        elif pair in self.highlight_links:
            color, width = theme.MST, 4
        elif pair in path_pairs:
            color, width = theme.ACCENT, 4
        self.create_line(x1, y1, x2, y2, fill=color, width=width, dash=dash)
        if self.show_delays:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            label = f"{link.delay} ms"
            if self.draggable:
                label += f" · cost {link.cost}"
            if link.blocked:
                label = "Blocked"
            if abs(x2 - x1) < 70:
                mx += 62
            if mx > w - 62:
                mx -= 120
            mx = max(60, mx)
            label_y = my - 12
            if abs(x2 - x1) < 200 and abs(label_y - min(y1, y2) - 38) < 18:
                label_y = my + 12
            tag = self.create_text(mx, label_y, text=label, fill=color,
                                   font=(theme.MONO_FAMILY, -11, "bold"))
            self._backing(tag)

    def _backing(self, tag):
        left, top, right, bottom = self.bbox(tag)
        box = self.create_rectangle(left - 3, top - 1, right + 3, bottom + 1,
                                    fill=theme.BG_CANVAS, outline="")
        self.tag_lower(box, tag)

    def _draw_device(self, device, w, h):
        x = device.x * w
        y = device.y * h
        color = theme.STATE_COLORS[device.state]
        self.create_rectangle(x - 25, y - 24, x + 25, y + 24, fill=theme.BG_CANVAS, outline="")
        if device.device_id == self.selected_id or device.device_id in self.path:
            self.create_rectangle(x - 28, y - 27, x + 28, y + 27,
                                  outline=theme.ACCENT, width=2)
        self.create_image(x, y, image=self.icon(device.device_type, color, 46))
        self.create_oval(x + 14, y - 25, x + 26, y - 13, outline=theme.BG_CARD,
                         fill=color, width=2)
        name = device.name
        if len(name) > 18:
            name = name[:16] + "…"
        tag = self.create_text(x, y + 38, text=name, fill=theme.TEXT,
                               font=(theme.FONT_FAMILY, -12, "bold"))
        left, top, right, bottom = self.bbox(tag)
        if left < 5:
            self.move(tag, 5 - left, 0)
        elif right > w - 5:
            self.move(tag, w - right - 5, 0)
        self._backing(tag)

    def _hover(self, event):
        if self.placement:
            self.preview(self.placement, event.x, event.y)
        elif self._device_at(event.x, event.y) and self.draggable:
            self.configure(cursor="fleur")
        elif self.on_edge_click and self._link_at(event.x, event.y):
            self.configure(cursor="hand2")
        else:
            self.configure(cursor="")

    def preview(self, kind, x, y):
        self.delete("preview")
        self.create_rectangle(x - 28, y - 28, x + 28, y + 28, outline=theme.ACCENT,
                              fill=theme.BG_CARD, width=2, dash=(4, 3), tags="preview")
        self.create_image(x, y, image=self.icon(kind, theme.ACCENT, 46), tags="preview")

    # Mouse handling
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
        if self.placement and self.on_place:
            self.on_place(self.placement, event.x, event.y)
            return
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
                d.x = min(1 - 32 / w, max(32 / w, event.x / w))
                d.y = min(1 - 51 / h, max(30 / h, event.y / h))
        self._moved = True
        self.refresh()

    def _on_release(self, event):
        if self._drag_id is not None and self._moved and self.on_node_moved:
            for d in self.devices:
                if d.device_id == self._drag_id:
                    self.on_node_moved(d)
        self._drag_id = None
