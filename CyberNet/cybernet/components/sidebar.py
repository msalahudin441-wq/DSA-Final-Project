import math
import tkinter as tk
import customtkinter as ctk

from cybernet import theme
from cybernet.components import icons

NAV_ITEMS = [
    ("dashboard", "Dashboard", "dashboard"),
    ("builder", "Network Builder", "network"),
    ("threat", "Threat Simulation", "threat"),
    ("defence", "Defence Analysis", "shield"),
    ("routing", "Packet Routing", "route"),
    ("alerts", "Security Alerts", "bell"),
    ("lab", "Algorithm Laboratory", "flask"),
]


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, on_navigate):
        super().__init__(parent, width=theme.SIDEBAR_WIDTH, fg_color=theme.BG_SIDEBAR, corner_radius=0)
        self.pack_propagate(False)
        self.buttons = {}
        self.icons_idle = {}
        self.icons_active = {}

        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(25, 21))
        ctk.CTkLabel(brand, text="", image=icons.make_logo(39)).pack(side="left")
        ctk.CTkLabel(brand, text="CyberNet", font=(theme.SERIF, 29, "bold"),
                     text_color=theme.BG, anchor="w").pack(side="left", padx=(9, 0))

        for i, item in enumerate(NAV_ITEMS):
            key, label, icon = item
            if i == 0:
                self.section("WORKSPACE")
            if i == 2:
                self.section("SIMULATION")
            if i == 6:
                self.section("ANALYSIS")
            self.icons_idle[key] = icons.make_icon(icon, theme.SIDE_TEXT, 19)
            self.icons_active[key] = icons.make_icon(icon, theme.LIME, 19)
            button = ctk.CTkButton(self, text=" " + label, image=self.icons_idle[key],
                                   anchor="w", height=43, corner_radius=2, border_spacing=9,
                                   fg_color="transparent", hover_color=theme.ACCENT_DARK,
                                   text_color=theme.SIDE_TEXT, font=theme.FONT_BODY,
                                   command=lambda k=key: on_navigate(k))
            button.pack(fill="x", padx=10, pady=1)
            self.buttons[key] = button

        ctk.CTkLabel(self, text="UET LAHORE  /  DSA", font=theme.LABEL, anchor="w",
                     text_color=theme.LIME).pack(side="bottom", fill="x", padx=21, pady=(4, 13))
        self.print = tk.Canvas(self, bg=theme.BG_SIDEBAR, height=156, highlightthickness=0)
        self.print.pack(side="bottom", fill="x")
        self.print.bind("<Configure>", self.draw_lines)

    def section(self, text):
        ctk.CTkFrame(self, height=1, fg_color="#386063").pack(fill="x", padx=20, pady=(13, 6))
        ctk.CTkLabel(self, text=text, text_color=theme.SIDE_MUTED, font=theme.LABEL, height=23,
                     anchor="w").pack(fill="x", padx=21, pady=(0, 4))

    def draw_lines(self, event):
        canvas = self.print
        canvas.delete("all")
        for row in range(24):
            points = []
            for x in range(-5, event.width + 6, 4):
                y = 50 + 3 * row + 26 * math.sin(x / 43 + row / 9)
                y += 12 * math.sin(x / 19 + row / 18)
                points.extend([x, y])
            color = "#396665"
            if row in (2, 13):
                color = theme.LIME
            canvas.create_line(points, fill=color, smooth=True)

    def set_active(self, key):
        for name, button in self.buttons.items():
            if name == key:
                button.configure(fg_color=theme.ACCENT_DARK, text_color=theme.LIME,
                                 image=self.icons_active[name])
            else:
                button.configure(fg_color="transparent", text_color=theme.SIDE_TEXT,
                                 image=self.icons_idle[name])
