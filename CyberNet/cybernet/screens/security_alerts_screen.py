import customtkinter as ctk

from cybernet import theme
from cybernet.components.buttons import danger_button, ghost_button, primary_button
from cybernet.components.cards import Card, StatCard
from cybernet.components.forms import LabeledCombo
from cybernet.components.log_panel import LogPanel
from cybernet.components.tables import DataTable
from cybernet.screens.base_screen import BaseScreen


class SecurityAlertsScreen(BaseScreen):
    TITLE = "Security Alerts"
    SUBTITLE = "Alerts are handled by severity using a priority queue"

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self.pending_only = False
        self.sort_name = None

        # severity counters
        tiles = ctk.CTkFrame(self, fg_color="transparent")
        tiles.grid(row=0, column=0, sticky="ew", padx=(theme.PAD, 8), pady=(0, 12))
        self.counters = {}
        for i, sev in enumerate(["Critical", "High", "Medium", "Low"]):
            tiles.grid_columnconfigure(i, weight=1, uniform="sev")
            card = StatCard(tiles, f"{sev} pending", 0, theme.SEVERITY_COLORS[sev])
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            self.counters[sev] = card

        # alert table
        table_card = Card(self, "Alert Queue")
        table_card.grid(row=1, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        table_card.body.grid_rowconfigure(0, weight=1)
        self.table = DataTable(table_card.body, [("id", "ID", 40), ("sev", "Severity", 80),
                                                 ("pri", "Priority", 60), ("src", "Source", 120),
                                                 ("msg", "Message", 260), ("time", "Time", 80),
                                                 ("status", "Status", 80)], height=12)
        self.table.grid(row=0, column=0, sticky="nsew")

        # controls
        side = self.make_side_panel()
        side.grid(row=0, column=1, rowspan=2, sticky="ns", padx=(0, theme.PAD - 6),
                  pady=(0, theme.PAD))

        actions = Card(side, "Actions")
        actions.pack(fill="x", pady=(0, 10))
        primary_button(actions.body, "Generate Random Alert", self.on_generate
                       ).grid(row=0, column=0, sticky="ew", pady=3)
        danger_button(actions.body, "Process Next (highest severity)", self.on_process
                      ).grid(row=1, column=0, sticky="ew", pady=3)
        self.sort_in = LabeledCombo(actions.body, "Sorting algorithm",
                                    ["Merge Sort", "Quick Sort", "Heap Sort",
                                     "Insertion Sort", "Bubble Sort"])
        self.sort_in.grid(row=2, column=0, sticky="ew", pady=(10, 3))
        ghost_button(actions.body, "Sort by Severity", self.on_sort
                     ).grid(row=3, column=0, sticky="ew", pady=3)
        ghost_button(actions.body, "Show Pending Only", self.on_pending_only
                     ).grid(row=4, column=0, sticky="ew", pady=3)
        ghost_button(actions.body, "Show All", self.on_all
                     ).grid(row=5, column=0, sticky="ew", pady=3)

        logs = Card(side, "Processing Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=220)
        self.log.grid(row=0, column=0, sticky="ew")

    def on_show(self):
        self.reload()

    def reload(self):
        alerts = self.backend.alerts
        if self.sort_name is not None:
            alerts = self.backend.sort_alerts(self.sort_name)
        if self.pending_only:
            pending = []
            for alert in alerts:
                if alert.status == "Pending":
                    pending.append(alert)
            alerts = pending
        self.table.set_rows(
            [(a.alert_id, a.severity, a.priority, a.source, a.message, a.timestamp[-8:], a.status)
             for a in alerts],
            tags=["muted" if a.status == "Processed" else a.severity.lower() for a in alerts])
        for sev, card in self.counters.items():
            card.set_value(sum(a.severity == sev and a.status == "Pending"
                               for a in self.backend.alerts))

    def on_generate(self):
        alert = self.backend.generate_alert()
        self.log.write(f"New {alert.severity} alert from {alert.source}.",
                       "danger" if alert.severity == "Critical" else "warning")
        self.reload()

    def on_process(self):
        alert = self.backend.process_next_alert()
        if alert:
            self.log.write(f"Processed #{alert.alert_id} [{alert.severity}] {alert.message}",
                           "success")
        else:
            self.log.write("No pending alerts.", "info")
        self.reload()

    def on_sort(self):
        self.sort_name = self.sort_in.get()
        self.reload()
        self.log.write(f"Sorted by severity using {self.sort_name}.", "accent")

    def on_pending_only(self):
        self.pending_only = True
        self.reload()
        self.log.write("Showing pending alerts.")

    def on_all(self):
        self.pending_only = False
        self.sort_name = None
        self.reload()
        self.log.write("Showing all alerts in creation order.")
