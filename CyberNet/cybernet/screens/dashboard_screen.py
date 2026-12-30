import customtkinter as ctk

from cybernet import theme
from cybernet.components.cards import Card, StatCard
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.components.tables import DataTable
from cybernet.components.buttons import ghost_button, primary_button
from cybernet.screens.base_screen import BaseScreen


class DashboardScreen(BaseScreen):
    TITLE = "Dashboard"
    SUBTITLE = "A live view of the network, device health and recent activity."

    def build(self):
        self.grid_columnconfigure(0, weight=3, uniform="main")
        self.grid_columnconfigure(1, weight=2, uniform="main")
        self.grid_rowconfigure(1, weight=1)

        tiles = ctk.CTkFrame(self, fg_color="transparent")
        tiles.grid(row=0, column=0, columnspan=2, sticky="ew", padx=theme.PAD, pady=(0, 12))
        self.stats = {}
        spec = [("devices", "Devices", theme.TEXT),
                ("links", "Connections", theme.TEXT),
                ("infected", "Infected", theme.DANGER),
                ("isolated", "Isolated", theme.ISOLATED),
                ("alerts", "Pending", theme.WARNING),
                ("avg_delay", "Avg. delay", theme.TEXT)]
        for i, (key, label, color) in enumerate(spec):
            tiles.grid_columnconfigure(i, weight=1, uniform="tiles")
            card = StatCard(tiles, label, "-", color)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 15, 0))
            self.stats[key] = card

        preview = Card(self, "Network Topology")
        preview.grid(row=1, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        primary_button(preview.heading, "Open Builder  →", self.open_builder).pack(side="right")
        preview.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(preview.body, show_delays=False)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self._legend(preview.body).grid(row=1, column=0, sticky="w", pady=(8, 0))

        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(8, theme.PAD), pady=(0, theme.PAD))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure((0, 1), weight=1, uniform="right")

        alerts = Card(right, "Latest Security Alerts")
        alerts.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        alerts.body.grid_rowconfigure(0, weight=1)
        self.alert_table = DataTable(alerts.body, [("sev", "Severity", 80),
                                                   ("src", "Source", 80),
                                                   ("msg", "Message", 220)], height=5)
        self.alert_table.grid(row=0, column=0, sticky="nsew")
        self.alert_empty = ctk.CTkLabel(alerts.body, text="No security alerts yet", font=theme.FONT_BODY,
                                        text_color=theme.TEXT_MUTED)
        self.alert_empty.grid(row=0, column=0)
        self.alert_action = ghost_button(alerts.body, "Open Security Alerts  →", self.open_alerts)
        self.alert_action.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        activity = Card(right, "Recent Activity")
        activity.grid(row=1, column=0, sticky="nsew")
        activity.body.grid_rowconfigure(0, weight=1)
        self.activity_table = DataTable(activity.body, [("id", "ID", 48), ("time", "Time", 76),
                                                        ("event", "Event", 300)], height=5)
        self.activity_table.grid(row=0, column=0, sticky="nsew")
        self.event_empty = ctk.CTkLabel(activity.body, text="Network edits will appear here.",
                                        font=theme.FONT_BODY, text_color=theme.TEXT_MUTED)
        self.event_empty.grid(row=0, column=0)
        search = ctk.CTkFrame(activity.body, fg_color="transparent")
        search.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        search.grid_columnconfigure(0, weight=1)
        self.event_input = ctk.CTkEntry(search, placeholder_text="Event ID", width=90,
                                             fg_color=theme.BG_CARD_ALT, border_color=theme.BORDER,
                                             text_color=theme.TEXT, placeholder_text_color=theme.TEXT_MUTED)
        self.event_input.grid(row=0, column=0, sticky="ew")
        ghost_button(search, "Find Event", self.find_event).grid(row=0, column=1, padx=5)
        self.recent = ctk.CTkButton(search, text="Recent", width=70, command=self.show_recent,
                                    fg_color=theme.ACCENT_DARK, text_color=theme.BG_CARD,
                                    hover_color=theme.BG_SIDEBAR, corner_radius=2)
        self.recent.grid(row=0, column=2)

    def open_builder(self):
        self.winfo_toplevel().show_screen("builder")

    def open_alerts(self):
        self.winfo_toplevel().show_screen("alerts")

    def show_recent(self):
        events = list(self.backend.event_log)
        rows = []
        for event_id, time, text in reversed(events[-10:]):
            rows.append((event_id, time.strftime("%H:%M:%S"), text))
        self.activity_table.set_rows(rows)
        if rows:
            self.event_empty.grid_remove()
        else:
            self.event_empty.grid()
        if self.event_input.get():
            self.event_input.delete(0, "end")

    def find_event(self):
        self.event_empty.grid_remove()
        try:
            event_id = int(self.event_input.get())
        except ValueError:
            self.activity_table.set_rows([("", "", "Enter a numeric event ID.")])
            return
        event = self.backend.get_event(event_id)
        if event is None:
            self.activity_table.set_rows([("", "", "Event not found.")])
            return
        event_id, time, text = event
        self.activity_table.set_rows([(event_id, time.strftime("%H:%M:%S"), text)])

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
        self.show_recent()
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

        latest = list(reversed(b.alerts[-8:]))
        if latest:
            self.alert_empty.grid_remove()
        else:
            self.alert_empty.grid()
        self.alert_table.set_rows([(a.severity, a.source, a.message) for a in latest],
                                  tags=[a.severity.lower() for a in latest])
