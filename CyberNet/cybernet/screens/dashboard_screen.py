"""
dashboard_screen.py
-------------------
Overview screen: statistic tiles, a read-only network preview,
recent activity and the latest alerts.
All numbers are computed from the BackendService, so they update
automatically when the real backend is connected.
"""

import customtkinter as ctk

from cybernet import theme
from cybernet.components.cards import Card, StatCard
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.components.tables import DataTable
from cybernet.data import sample_data
from cybernet.screens.base_screen import BaseScreen


class DashboardScreen(BaseScreen):
    TITLE = "Dashboard"
    SUBTITLE = "Live overview of the virtual network"

    def build(self):
        self.grid_columnconfigure(0, weight=3, uniform="main")
        self.grid_columnconfigure(1, weight=2, uniform="main")
        self.grid_rowconfigure(1, weight=1)

        # --- row 0: stat tiles ---
        tiles = ctk.CTkFrame(self, fg_color="transparent")
        tiles.grid(row=0, column=0, columnspan=2, sticky="ew", padx=theme.PAD, pady=(0, 12))
        self.stats = {}
        spec = [("devices", "Total Devices", theme.ACCENT),
                ("links", "Connections", theme.PURPLE),
                ("infected", "Infected", theme.DANGER),
                ("isolated", "Isolated", theme.ISOLATED),
                ("alerts", "Pending Alerts", theme.WARNING),
                ("avg_delay", "Avg. Link Delay", theme.SUCCESS)]
        for i, (key, label, color) in enumerate(spec):
            tiles.grid_columnconfigure(i, weight=1, uniform="tiles")
            card = StatCard(tiles, label, "-", color)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            self.stats[key] = card

        # --- row 1 left: network preview ---
        preview = Card(self, "Network Topology")
        preview.grid(row=1, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        preview.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(preview.body, show_delays=False)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self._legend(preview.body).grid(row=1, column=0, sticky="w", pady=(8, 0))

        # --- row 1 right: activity + alerts ---
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(8, theme.PAD), pady=(0, theme.PAD))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure((0, 1), weight=1, uniform="right")

        alerts = Card(right, "Latest Security Alerts")
        alerts.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        alerts.body.grid_rowconfigure(0, weight=1)
        self.alert_table = DataTable(alerts.body, [("sev", "Severity", 80),
                                                   ("src", "Source", 110),
                                                   ("msg", "Message", 220)], height=5)
        self.alert_table.grid(row=0, column=0, sticky="nsew")

        activity = Card(right, "Recent Activity")
        activity.grid(row=1, column=0, sticky="nsew")
        activity.body.grid_rowconfigure(0, weight=1)
        self.activity_table = DataTable(activity.body, [("time", "Time", 80),
                                                        ("event", "Event", 300)], height=5)
        self.activity_table.grid(row=0, column=0, sticky="nsew")
        self.activity_table.set_rows(sample_data.get_sample_recent_activity())

    def _legend(self, parent):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        for i, (name, color) in enumerate([("Healthy", theme.SUCCESS), ("Infected", theme.DANGER),
                                           ("Isolated", theme.ISOLATED),
                                           ("Suspicious", theme.WARNING)]):
            ctk.CTkLabel(box, text="●", text_color=color, font=theme.FONT_BODY
                         ).grid(row=0, column=i * 2, padx=(0 if i == 0 else 14, 3))
            ctk.CTkLabel(box, text=name, text_color=theme.TEXT_MUTED, font=theme.FONT_SMALL
                         ).grid(row=0, column=i * 2 + 1)
        return box

    def on_show(self):
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        pending = [a for a in b.alerts if a.status == "Pending"]
        delays = [l.delay for l in b.links]
        values = {
            "devices": len(b.devices),
            "links": len(b.links),
            "infected": sum(d.state == "infected" for d in b.devices),
            "isolated": sum(d.state == "isolated" for d in b.devices),
            "alerts": len(pending),
            "avg_delay": f"{sum(delays) / len(delays):.1f} ms" if delays else "-",
        }
        for key, card in self.stats.items():
            card.set_value(values[key])

        latest = sorted(b.alerts, key=lambda a: a.alert_id, reverse=True)[:8]
        self.alert_table.set_rows([(a.severity, a.source, a.message) for a in latest],
                                  tags=[a.severity.lower() for a in latest])
