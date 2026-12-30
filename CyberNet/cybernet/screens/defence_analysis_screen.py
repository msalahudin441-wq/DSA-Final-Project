import customtkinter as ctk

from cybernet import theme
from cybernet.components.buttons import danger_button, ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo
from cybernet.components.log_panel import LogPanel
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.components.tables import DataTable
from cybernet.screens.base_screen import BaseScreen


class DefenceAnalysisScreen(BaseScreen):
    TITLE = "Defence Analysis"
    SUBTITLE = "Isolate devices and test whether the remaining network stays connected"

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        canvas_card = Card(self, "Defence Map (click a device to select it)")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(canvas_card.body, show_delays=False)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.on_node_click = self.on_node_clicked

        side = self.make_side_panel()
        side.grid(row=0, column=1, sticky="ns", padx=(0, theme.PAD - 6), pady=(0, theme.PAD))

        actions = Card(side, "Isolation")
        actions.pack(fill="x", pady=(0, 10))
        self.device_in = LabeledCombo(actions.body, "Device", [], self.select_device)
        self.device_in.grid(row=0, column=0, sticky="ew", pady=3)
        danger_button(actions.body, "Isolate Device", self.on_isolate
                      ).grid(row=1, column=0, sticky="ew", pady=3)
        ghost_button(actions.body, "Restore Device", self.on_restore
                     ).grid(row=2, column=0, sticky="ew", pady=3)
        ghost_button(actions.body, "Isolate All Infected", self.on_isolate_infected
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        analysis = Card(side, "Connectivity Analysis")
        analysis.pack(fill="x", pady=(0, 10))
        primary_button(analysis.body, "Check Connectivity", self.on_check
                       ).grid(row=0, column=0, sticky="ew", pady=3)
        self.summary = ctk.CTkLabel(analysis.body, text="Not analysed yet",
                                    font=theme.FONT_BODY, text_color=theme.TEXT_MUTED,
                                    anchor="w", justify="left", wraplength=280)
        self.summary.grid(row=1, column=0, sticky="ew", pady=(6, 4))
        self.components = DataTable(analysis.body, [("n", "#", 30), ("size", "Size", 50),
                                                    ("devices", "Devices", 200)], height=4)
        self.components.grid(row=2, column=0, sticky="ew")

        logs = Card(side, "Defence Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=140)
        self.log.grid(row=0, column=0, sticky="ew")

    def on_show(self):
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        self.device_in.set_values([d.name for d in b.devices])

        self.select_device(self.device_in.get())
        self.on_check()

    def select_device(self, name):
        device = self.backend.get_device_by_name(name)
        if device is None:
            self.canvas.set_selected(None)
        else:
            self.canvas.set_selected(device.device_id)

    def on_node_clicked(self, device):
        self.device_in.set(device.name)
        self.canvas.set_selected(device.device_id)

    def _selected(self):
        device = self.backend.get_device_by_name(self.device_in.get())
        if device is None:
            self.log.write("Add a device in Network Builder first.", "warning")
        return device

    def on_isolate(self):
        d = self._selected()
        if d:
            self.backend.isolate_device(d.device_id)
            self.log.write(f"{d.name} isolated from the network.", "warning")
            self.canvas.refresh()
            self.on_check()

    def on_restore(self):
        d = self._selected()
        if d:
            self.backend.restore_device(d.device_id)
            self.log.write(f"{d.name} restored.", "success")
            self.canvas.refresh()
            self.on_check()

    def on_isolate_infected(self):
        infected = [d for d in self.backend.devices if d.state == "infected"]
        if not infected:
            self.log.write("No infected devices. Run a Threat Simulation first.", "info")
            return
        for d in infected:
            self.backend.isolate_device(d.device_id)
            self.log.write(f"{d.name} isolated.", "warning")
        self.canvas.refresh()
        self.on_check()

    def on_check(self):
        groups = self.backend.check_connectivity()
        rows = []
        for i, group in enumerate(groups, 1):
            names = ", ".join(self.backend.get_device(g).name for g in group
                              if self.backend.get_device(g))
            rows.append((i, len(group), names))
        self.components.set_rows(rows)
        if len(groups) == 0:
            self.summary.configure(text="No active devices.", text_color=theme.TEXT_MUTED)
        elif len(groups) == 1:
            self.summary.configure(text="Network is fully connected (1 group).",
                                   text_color=theme.SUCCESS)
        else:
            self.summary.configure(text=f"Network is split into {len(groups)} groups.",
                                   text_color=theme.WARNING)
        self.log.write(f"Connectivity check: {len(groups)} group(s).", "accent")
