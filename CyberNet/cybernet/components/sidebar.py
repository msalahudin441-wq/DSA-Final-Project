"""
sidebar.py
----------
Left navigation bar. The sidebar does not know about screens; it just
calls  on_navigate(screen_key)  when a button is clicked.
main_window.py decides what to show.
"""

import customtkinter as ctk

from cybernet import theme
from cybernet.components import icons

# (key, label, icon name)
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
        super().__init__(parent, width=theme.SIDEBAR_WIDTH, fg_color=theme.BG_SIDEBAR,
                         corner_radius=0)
        self.grid_propagate(False)
        self.on_navigate = on_navigate
        self.buttons = {}
        self.icons_idle = {}
        self.icons_active = {}

        # --- logo ---
        logo = ctk.CTkFrame(self, fg_color="transparent")
        logo.pack(fill="x", padx=18, pady=(22, 24))
        ctk.CTkLabel(logo, text="", image=icons.make_logo(38)).pack(side="left")
        names = ctk.CTkFrame(logo, fg_color="transparent")
        names.pack(side="left", padx=10)
        ctk.CTkLabel(names, text="CyberNet", font=(theme.FONT_FAMILY, 20, "bold"),
                     text_color=theme.TEXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(names, text="Security Analysis", font=theme.FONT_SMALL,
                     text_color=theme.ACCENT, anchor="w").pack(anchor="w")

        ctk.CTkLabel(self, text="  NAVIGATION", font=(theme.FONT_FAMILY, 10, "bold"),
                     text_color=theme.TEXT_DIM, anchor="w").pack(fill="x", padx=18, pady=(0, 6))

        # --- navigation buttons ---
        for key, label, icon_name in NAV_ITEMS:
            self.icons_idle[key] = icons.make_icon(icon_name, theme.TEXT_MUTED)
            self.icons_active[key] = icons.make_icon(icon_name, theme.ACCENT)
            btn = ctk.CTkButton(self, text="  " + label, image=self.icons_idle[key],
                                anchor="w", height=42, corner_radius=8,
                                fg_color="transparent", hover_color=theme.BG_CARD_ALT,
                                text_color=theme.TEXT_MUTED, font=theme.FONT_BODY,
                                command=lambda k=key: self.on_navigate(k))
            btn.pack(fill="x", padx=12, pady=2)
            self.buttons[key] = btn

        # --- footer ---
        ctk.CTkLabel(self, text="DSA Final Project\nUET Lahore", font=theme.FONT_SMALL,
                     text_color=theme.TEXT_DIM, justify="left", anchor="w"
                     ).pack(side="bottom", fill="x", padx=20, pady=18)

    def set_active(self, key):
        for k, btn in self.buttons.items():
            active = (k == key)
            btn.configure(fg_color=theme.ACCENT_DARK if active else "transparent",
                          text_color=theme.ACCENT if active else theme.TEXT_MUTED,
                          image=self.icons_active[k] if active else self.icons_idle[k])
