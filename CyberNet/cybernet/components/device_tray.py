import tkinter as tk
from cybernet import theme
from .device_icons import device_icon


class DeviceTray(tk.Canvas):
    def __init__(self, parent, canvas, place, select):
        super().__init__(parent, bg=theme.BG_CARD, height=77, width=1,
                         highlightthickness=1, highlightbackground=theme.BORDER, cursor="hand2")
        self.canvas = canvas
        self.place_device = place
        self.select = select
        self.on_cancel = None
        self.images = {}
        for kind in theme.DEVICE_TYPES:
            self.images[kind] = device_icon(self, kind, theme.ACCENT_DARK, 39)
        self.active = None
        self.dragging = False
        self.hover = None
        self.bind("<Configure>", self.draw)
        self.bind("<Button-1>", self.press)
        self.bind("<B1-Motion>", self.drag)
        self.bind("<ButtonRelease-1>", self.release)
        self.bind("<Motion>", self.motion)
        self.bind("<Leave>", self.leave)
        self.winfo_toplevel().bind("<Escape>", self.cancel, add="+")

    def draw(self, event=None):
        self.delete("all")
        width = self.winfo_width() / 4
        for index, kind in enumerate(theme.DEVICE_TYPES):
            left = index * width
            center = left + width / 2
            if kind == self.active or kind == self.hover:
                self.create_rectangle(left + 1, 1, left + width - 1, 78, fill=theme.WASH, outline="")
            if kind == self.active:
                self.create_rectangle(left + 1, 1, left + width - 1, 4, fill=theme.ACCENT, outline="")
            if index > 0:
                self.create_line(left, 10, left, 69, fill=theme.BORDER)
            for x in (left + 11, left + 15):
                for y in (32, 37, 42):
                    self.create_rectangle(x, y, x + 1, y + 1, outline=theme.TEXT_DIM)
            self.create_image(center, 27, image=self.images[kind])
            self.create_text(center, 60, text=kind, font=(theme.FONT_FAMILY, -12, "bold"),
                             fill=theme.TEXT)

    def kind_at(self, x):
        index = int(4 * x / self.winfo_width())
        return theme.DEVICE_TYPES[max(0, min(index, 3))]

    def motion(self, event):
        kind = self.kind_at(event.x)
        if kind != self.hover:
            self.hover = kind
            self.draw()

    def leave(self, event):
        self.hover = None
        self.draw()

    def press(self, event):
        self.cancel()
        self.active = self.kind_at(event.x)
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.select(self.active)
        self.draw()

    def position(self, event):
        x = event.x_root - self.canvas.winfo_rootx()
        y = event.y_root - self.canvas.winfo_rooty()
        if 0 <= x < self.canvas.winfo_width() and 0 <= y < self.canvas.winfo_height():
            return x, y
        return None

    def drag(self, event):
        if self.active is None:
            return
        if abs(event.x_root - self.start_x) + abs(event.y_root - self.start_y) > 5:
            self.dragging = True
        point = self.position(event)
        if point is None:
            self.canvas.delete("preview")
        else:
            self.canvas.preview(self.active, point[0], point[1])

    def release(self, event):
        if self.active is None:
            return
        point = self.position(event)
        if point is not None:
            self.place_device(self.active, point[0], point[1])
        elif self.dragging:
            self.cancel()
        else:
            self.canvas.placement = self.active
            self.canvas.configure(cursor="crosshair")

    def cancel(self, event=None):
        self.active = None
        self.dragging = False
        self.canvas.placement = None
        self.canvas.delete("preview")
        self.canvas.configure(cursor="")
        if self.on_cancel:
            self.on_cancel()
        self.draw()
