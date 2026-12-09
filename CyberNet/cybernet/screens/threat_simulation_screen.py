"""
threat_simulation_screen.py
---------------------------
Pick a starting device, press Start and watch the infection spread.

Backend hooks used here:
    simulate_infection(start_id, rules)  -> list of steps (BFS levels)
    traverse_dfs(start_id)               -> visit order (DFS)

The screen only animates the steps it receives. The spreading logic
(BFS with a Queue) will live in the backend.
"""

import customtkinter as ctk

from cybernet import theme
from cybernet.components.buttons import danger_button, ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo
from cybernet.components.log_panel import LogPanel
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.screens.base_screen import BaseScreen


class ThreatSimulationScreen(BaseScreen):
    TITLE = "Threat Simulation"
    SUBTITLE = "Choose an infected device and observe how the threat spreads"

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.steps = []
        self.step_index = 0
        self._job = None

        canvas_card = Card(self, "Infection Map")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(canvas_card.body, show_delays=False)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.progress = ctk.CTkProgressBar(canvas_card.body, progress_color=theme.DANGER,
                                           fg_color=theme.BG_CARD_ALT, height=8)
        self.progress.set(0)
        self.progress.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        self.step_label = ctk.CTkLabel(canvas_card.body, text="Step 0", font=theme.FONT_SMALL,
                                       text_color=theme.TEXT_MUTED, anchor="w")
        self.step_label.grid(row=2, column=0, sticky="ew")

        side = self.make_side_panel()
        side.grid(row=0, column=1, sticky="ns", padx=(0, theme.PAD - 6), pady=(0, theme.PAD))

        setup = Card(side, "Simulation Setup")
        setup.pack(fill="x", pady=(0, 10))
        self.start_in = LabeledCombo(setup.body, "Patient zero (first infected device)", [])
        self.start_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.mode_in = LabeledCombo(setup.body, "Traversal", ["BFS (Queue)", "DFS (Stack)"])
        self.mode_in.grid(row=1, column=0, sticky="ew", pady=3)

        ctk.CTkLabel(setup.body, text="Security rules", font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w"
                     ).grid(row=2, column=0, sticky="ew", pady=(8, 2))
        self.rule_vars = {}
        for i, rule in enumerate(["Firewalls block infection", "Servers are more vulnerable",
                                  "Routers pass infection on"]):
            var = ctk.BooleanVar(value=(i != 1))
            ctk.CTkCheckBox(setup.body, text=rule, variable=var, font=theme.FONT_SMALL,
                            fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER,
                            text_color=theme.TEXT, border_color=theme.BORDER
                            ).grid(row=3 + i, column=0, sticky="w", pady=2)
            self.rule_vars[rule] = var

        ctk.CTkLabel(setup.body, text="Animation speed", font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w"
                     ).grid(row=6, column=0, sticky="ew", pady=(10, 0))
        self.speed = ctk.CTkSlider(setup.body, from_=200, to=1500, number_of_steps=13,
                                   progress_color=theme.ACCENT, button_color=theme.ACCENT)
        self.speed.set(700)
        self.speed.grid(row=7, column=0, sticky="ew", pady=(2, 6))

        controls = Card(side, "Controls")
        controls.pack(fill="x", pady=(0, 10))
        danger_button(controls.body, "Start Infection", self.on_start
                      ).grid(row=0, column=0, sticky="ew", pady=3)
        primary_button(controls.body, "Next Step", self.on_step
                       ).grid(row=1, column=0, sticky="ew", pady=3)
        ghost_button(controls.body, "Pause", self.on_pause
                     ).grid(row=2, column=0, sticky="ew", pady=3)
        ghost_button(controls.body, "Reset Network", self.on_reset
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        logs = Card(side, "Event Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=170)
        self.log.grid(row=0, column=0, sticky="ew")

    # ------------------------------------------------------------------
    def on_show(self):
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        names = [d.name for d in b.devices]
        self.start_in.set_values(names)

    def on_start(self):
        self.on_pause()
        start = self.backend.get_device_by_name(self.start_in.get())
        if not start:
            return
        rules = [r for r, v in self.rule_vars.items() if v.get()]
        if self.mode_in.get().startswith("DFS"):
            order = self.backend.traverse_dfs(start.device_id)
            self.steps = [[i] for i in order]          # one device per step
        else:
            self.steps = self.backend.simulate_infection(start.device_id, rules)
        self.steps = [s for s in self.steps if s]
        self.step_index = 0
        for d in self.backend.devices:
            if d.state == "infected":
                d.state = "healthy"
        self.log.write(f"Simulation started from {start.name} ({self.mode_in.get()}).", "danger")
        self.on_step()
        self._schedule_next()

    def on_step(self):
        if self.step_index >= len(self.steps):
            return False
        for device_id in self.steps[self.step_index]:
            d = self.backend.get_device(device_id)
            if d and d.state != "isolated":
                d.state = "infected"
                self.log.write(f"Step {self.step_index + 1}: {d.name} infected.", "danger")
        self.step_index += 1
        self.canvas.refresh()
        self.progress.set(self.step_index / max(len(self.steps), 1))
        self.step_label.configure(text=f"Step {self.step_index} of {len(self.steps)}")
        if self.step_index == len(self.steps):
            infected = sum(d.state == "infected" for d in self.backend.devices)
            self.log.write(f"Simulation finished. {infected} devices infected.", "warning")
        return True

    def _schedule_next(self):
        if self.step_index < len(self.steps):
            self._job = self.after(int(self.speed.get()), self._auto_step)

    def _auto_step(self):
        self._job = None
        if self.on_step():
            self._schedule_next()

    def on_pause(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None

    def on_reset(self):
        self.on_pause()
        for d in self.backend.devices:
            d.state = "healthy"
        self.steps, self.step_index = [], 0
        self.progress.set(0)
        self.step_label.configure(text="Step 0")
        self.canvas.refresh()
        self.log.write("Network reset. All devices healthy.", "success")
