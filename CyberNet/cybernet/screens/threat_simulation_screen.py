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
            label = rule
            if rule == "Servers are more vulnerable":
                label = "Visit servers first"
            ctk.CTkCheckBox(setup.body, text=label, variable=var, font=theme.FONT_SMALL,
                            fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER, checkmark_color=theme.BG_CARD,
                            text_color=theme.TEXT, border_color=theme.BORDER
                            ).grid(row=3 + i, column=0, sticky="w", pady=2)
            self.rule_vars[rule] = var

        ctk.CTkLabel(setup.body, text="Time per step (0.2 to 1.5 seconds)", font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w"
                     ).grid(row=6, column=0, sticky="ew", pady=(10, 0))
        self.speed = ctk.CTkSlider(setup.body, from_=200, to=1500, number_of_steps=13,
                                   progress_color=theme.ACCENT, button_color=theme.ACCENT, button_hover_color=theme.ACCENT_HOVER)
        self.speed.set(700)
        self.speed.grid(row=7, column=0, sticky="ew", pady=(2, 6))

        controls = Card(side, "Controls")
        controls.pack(fill="x", pady=(0, 10))
        danger_button(controls.body, "Start Infection", self.on_start
                      ).grid(row=0, column=0, sticky="ew", pady=3)
        primary_button(controls.body, "Next Step", self.on_step
                       ).grid(row=1, column=0, sticky="ew", pady=3)
        self.pause_button = ghost_button(controls.body, "Pause", self.toggle_pause)
        self.pause_button.grid(row=2, column=0, sticky="ew", pady=3)
        ghost_button(controls.body, "Reset Infection", self.on_reset
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        logs = Card(side, "Event Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=170)
        self.log.grid(row=0, column=0, sticky="ew")

    def on_show(self):
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        names = [d.name for d in b.devices]
        self.start_in.set_values(names)

    def on_start(self):
        self.on_pause()
        start = self.backend.get_device_by_name(self.start_in.get())
        if start is None:
            self.log.write("Add a device in Network Builder first.", "warning")
            return

        rules = []
        for rule, value in self.rule_vars.items():
            if value.get():
                rules.append(rule)

        try:
            if self.mode_in.get().startswith("DFS"):
                order = self.backend.traverse_dfs(start.device_id, rules)
                steps = []
                for device_id in order:
                    steps.append([device_id])
            else:
                steps = self.backend.simulate_infection(start.device_id, rules)
        except ValueError as error:
            self.log.write(str(error), "warning")
            return

        self.backend.reset_infection()
        self.steps = steps
        self.pause_button.configure(text="Pause")
        self.step_index = 0
        self.log.write(f"Starting from {start.name} with {self.mode_in.get()}.", "accent")
        self.auto_step()

    def on_step(self):
        self.on_pause()
        if self.step_index >= len(self.steps):
            self.log.write("Start a simulation first.", "info")
            return
        self.apply_step()
        if self.step_index < len(self.steps):
            self.pause_button.configure(text="Resume")

    def apply_step(self):
        changed = self.backend.apply_infection_step(self.steps[self.step_index])
        self.step_index += 1
        for device_id in changed:
            device = self.backend.get_device(device_id)
            self.log.write(f"Step {self.step_index}: {device.name} infected.", "danger")

        self.canvas.refresh()
        self.progress.set(self.step_index / len(self.steps))
        self.step_label.configure(text=f"Step {self.step_index} of {len(self.steps)}")
        if self.step_index == len(self.steps):
            total = 0
            for device in self.backend.devices:
                if device.state == "infected":
                    total += 1
            self.pause_button.configure(text="Pause")
            self.log.write(f"Finished. Infected devices: {total}.", "warning")

    def auto_step(self):
        self._job = None
        self.apply_step()
        if self.step_index < len(self.steps):
            self._job = self.after(int(self.speed.get()), self.auto_step)

    def toggle_pause(self):
        if self._job is not None:
            self.on_pause()
        elif self.step_index < len(self.steps):
            self.pause_button.configure(text="Pause")
            self.auto_step()

    def on_pause(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
            self.pause_button.configure(text="Resume")

    def on_hide(self):
        self.on_pause()
        self.steps = []
        self.step_index = 0
        self.progress.set(0)
        self.step_label.configure(text="Step 0")
        self.pause_button.configure(text="Pause")

    def on_reset(self):
        self.on_hide()
        self.backend.reset_infection()
        self.canvas.refresh()
        self.log.write("Simulation reset. Isolated devices stay isolated.", "success")
