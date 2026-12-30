import customtkinter as ctk

from cybernet import theme
from cybernet.components.buttons import danger_button, ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo
from cybernet.components.log_panel import LogPanel
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.screens.base_screen import BaseScreen


class PacketRoutingScreen(BaseScreen):
    TITLE = "Packet Routing"
    SUBTITLE = "Find the fastest route. Click any link to block or unblock it."

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.last_path = []
        self.sending = False

        canvas_card = Card(self, "Routing map")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(canvas_card.body)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.on_edge_click = self.on_link_clicked
        key = ctk.CTkFrame(canvas_card.body, fg_color="transparent")
        key.grid(row=1, column=0, sticky="w", pady=(6, 0))
        ctk.CTkLabel(key, text="━━  Shortest path", text_color=theme.ACCENT,
                     font=theme.FONT_SMALL).pack(side="left")
        ctk.CTkLabel(key, text="┄┄  Blocked link", text_color=theme.BLOCKED,
                     font=theme.FONT_SMALL).pack(side="left", padx=22)

        side = self.make_side_panel()
        side.grid(row=0, column=1, sticky="ns", padx=(0, theme.PAD - 6), pady=(0, theme.PAD))

        route = Card(side, "Route Request")
        route.pack(fill="x", pady=(0, 10))
        self.src_in = LabeledCombo(route.body, "Source device", [], self.selection_changed)
        self.src_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.dst_in = LabeledCombo(route.body, "Destination device", [], self.selection_changed)
        self.dst_in.grid(row=1, column=0, sticky="ew", pady=3)
        primary_button(route.body, "Find Shortest Path", self.on_find
                       ).grid(row=2, column=0, sticky="ew", pady=(8, 3))
        ghost_button(route.body, "Find Alternative Route", self.on_alternative
                     ).grid(row=3, column=0, sticky="ew", pady=3)
        ghost_button(route.body, "Send Packet (animate)", self.on_send
                     ).grid(row=4, column=0, sticky="ew", pady=3)
        ghost_button(route.body, "Clear Route", self.on_clear
                     ).grid(row=5, column=0, sticky="ew", pady=3)

        result = Card(side, "Route Result")
        result.pack(fill="x", pady=(0, 10))
        self.path_label = ctk.CTkLabel(result.body, text="No route yet", font=theme.FONT_BODY,
                                       text_color=theme.TEXT, anchor="w", justify="left",
                                       wraplength=280)
        self.path_label.grid(row=0, column=0, sticky="ew")
        self.delay_label = ctk.CTkLabel(result.body, text="Total delay: -",
                                        font=theme.FONT_HEADING, text_color=theme.ACCENT,
                                        anchor="w")
        self.delay_label.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        blocked = Card(side, "Blocked Connections")
        blocked.pack(fill="x", pady=(0, 10))
        self.blocked_label = ctk.CTkLabel(blocked.body, text="None", font=theme.FONT_SMALL,
                                          text_color=theme.TEXT_MUTED, anchor="w",
                                          justify="left", wraplength=280)
        self.blocked_label.grid(row=0, column=0, sticky="ew")
        danger_button(blocked.body, "Unblock All Links", self.on_unblock_all
                      ).grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self.link_in = LabeledCombo(blocked.body, "Connection", [])
        self.link_in.grid(row=2, column=0, sticky="ew", pady=3)
        ghost_button(blocked.body, "Block / Unblock Selected", self.toggle_selected
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        logs = Card(side, "Packet Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=150)
        self.log.grid(row=0, column=0, sticky="ew")

    def on_show(self):
        self.on_clear()
        self.canvas.set_graph(self.backend.devices, self.backend.links)
        names = []
        for device in self.backend.devices:
            names.append(device.name)
        self.src_in.set_values(names)
        self.dst_in.set_values(names[::-1])
        if len(names) > 1 and self.dst_in.get() == self.src_in.get():
            self.dst_in.set(names[0])
            if self.dst_in.get() == self.src_in.get():
                self.dst_in.set(names[1])
        self.update_blocked()

    def selection_changed(self, value):
        self.on_clear()

    def on_hide(self):
        self.on_clear()

    def _ids(self):
        source = self.backend.get_device_by_name(self.src_in.get())
        target = self.backend.get_device_by_name(self.dst_in.get())
        if source is None or target is None or source == target:
            self.log.write("Choose two different devices.", "warning")
            return None
        return source.device_id, target.device_id

    def _show_result(self, result):
        self.last_path = result.path
        self.canvas.set_path(result.path)
        if not result.found:
            self.path_label.configure(text=result.message)
            self.delay_label.configure(text="Total delay: -")
            self.log.write(result.message, "warning")
            return

        names = []
        for device_id in result.path:
            names.append(self.backend.get_device(device_id).name)
        self.path_label.configure(text="  →  ".join(names))
        self.delay_label.configure(text=f"Total delay: {result.total_delay} ms")
        self.log.write(f"{result.message} ({result.total_delay} ms).", "success")

    def on_find(self):
        self.on_clear()
        ids = self._ids()
        if ids is not None:
            source, target = ids
            result = self.backend.find_shortest_path(source, target)
            self._show_result(result)

    def on_alternative(self):
        self.on_clear()
        ids = self._ids()
        if ids is not None:
            source, target = ids
            blocked = []
            for link in self.backend.links:
                if link.blocked:
                    blocked.append((link.source, link.target))
            result = self.backend.find_alternative_path(source, target, blocked)
            self._show_result(result)

    def on_send(self):
        ids = self._ids()
        if ids is None:
            self.on_clear()
            return

        source, target = ids
        self.backend.enqueue_packet(source, target)
        if self.sending:
            self.log.write(f"Waiting packets: {len(self.backend.packet_queue)}")
        else:
            self.send_next()

    def send_next(self):
        while not self.backend.packet_queue.is_empty():
            source, target = self.backend.dequeue_packet()
            result = self.backend.find_shortest_path(source, target)
            self._show_result(result)
            if result.found:
                self.sending = True
                self.log.write("Sending packet...", "accent")
                self.canvas.animate_packet(result.path, self.delivered)
                return

    def delivered(self):
        self.sending = False
        source = self.backend.get_device(self.last_path[0])
        target = self.backend.get_device(self.last_path[-1])
        message = f"Packet delivered from {source.name} to {target.name}"
        event_id = self.backend.record_event(message)
        self.log.write(f"Event {event_id} | {message}", "success")
        self.send_next()

    def on_clear(self):
        self.canvas.stop_animation()
        if self.sending:
            self.backend.record_event("Cancelled packet in transit")
            self.log.write("Packet cancelled.", "warning")
        self.sending = False
        self.backend.cancel_pending_packets()
        self.last_path = []
        self.canvas.set_path([])
        self.path_label.configure(text="No route yet")
        self.delay_label.configure(text="Total delay: -")

    def on_link_clicked(self, link):
        self.on_clear()
        self.backend.set_link_blocked(link.source, link.target, not link.blocked)
        name = self.link_name(link)
        if link.blocked:
            self.log.write(f"Blocked {name}.", "warning")
        else:
            self.log.write(f"Unblocked {name}.", "success")
        self.canvas.refresh()
        self.update_blocked()
        self.link_in.set(name)

    def on_unblock_all(self):
        self.on_clear()
        for link in self.backend.links:
            self.backend.set_link_blocked(link.source, link.target, False)
        self.canvas.refresh()
        self.update_blocked()
        self.log.write("All links unblocked.", "success")

    def link_name(self, link):
        source = self.backend.get_device(link.source)
        target = self.backend.get_device(link.target)
        return f"{source.device_id}. {source.name} ↔ {target.device_id}. {target.name}"

    def toggle_selected(self):
        name = self.link_in.get()
        if name in self.connections:
            self.on_link_clicked(self.connections[name])
        else:
            self.log.write("Connect two devices in Network Builder first.", "warning")

    def update_blocked(self):
        self.connections = {}
        blocked = []
        for link in self.backend.links:
            name = self.link_name(link)
            self.connections[name] = link
            if link.blocked:
                blocked.append(name)
        self.link_in.set_values(list(self.connections))
        if not blocked:
            blocked.append("None")
        self.blocked_label.configure(text="\n".join(blocked))
