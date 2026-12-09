"""
packet_routing_screen.py
------------------------
Send a virtual packet between two devices.

Backend hooks used here:
    find_shortest_path(source_id, target_id)                -> PacketResult (Dijkstra)
    find_alternative_path(source_id, target_id, blocked)    -> PacketResult
    set_link_blocked(a_id, b_id, blocked)
"""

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
    SUBTITLE = "Find the lowest-delay route and reroute when a connection is blocked"

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.last_path = []

        canvas_card = Card(self, "Routing Map (click a link to block / unblock it)")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(canvas_card.body)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.on_edge_click = self.on_link_clicked

        side = self.make_side_panel()
        side.grid(row=0, column=1, sticky="ns", padx=(0, theme.PAD - 6), pady=(0, theme.PAD))

        route = Card(side, "Route Request")
        route.pack(fill="x", pady=(0, 10))
        self.src_in = LabeledCombo(route.body, "Source device", [])
        self.src_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.dst_in = LabeledCombo(route.body, "Destination device", [])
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

        logs = Card(side, "Packet Log")
        logs.pack(fill="x")
        self.log = LogPanel(logs.body, height=130)
        self.log.grid(row=0, column=0, sticky="ew")

    # ------------------------------------------------------------------
    def on_show(self):
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        names = [d.name for d in b.devices]
        self.src_in.set_values(names)
        self.dst_in.set_values(names[::-1])
        self._update_blocked()

    def _ids(self):
        a = self.backend.get_device_by_name(self.src_in.get())
        b = self.backend.get_device_by_name(self.dst_in.get())
        if not a or not b or a.device_id == b.device_id:
            self.log.write("Choose two different devices.", "warning")
            return None
        return a.device_id, b.device_id

    def _show_result(self, result):
        if not result.found:
            self.path_label.configure(text="No route available.")
            self.delay_label.configure(text="Total delay: -")
            self.canvas.set_path([])
            self.log.write(result.message or "No route found.", "danger")
            return
        self.last_path = result.path
        names = [self.backend.get_device(i).name for i in result.path
                 if self.backend.get_device(i)]
        self.path_label.configure(text="  ->  ".join(names))
        self.delay_label.configure(text=f"Total delay: {result.total_delay} ms")
        self.canvas.set_path(result.path)
        self.log.write(f"{result.message}  ({result.total_delay} ms)", "success")

    def on_find(self):
        ids = self._ids()
        if ids:
            self._show_result(self.backend.find_shortest_path(*ids))

    def on_alternative(self):
        ids = self._ids()
        if ids:
            blocked = [(l.source, l.target) for l in self.backend.links if l.blocked]
            self._show_result(self.backend.find_alternative_path(*ids, blocked))

    def on_send(self):
        if not self.last_path:
            self.on_find()
        if self.last_path:
            self.log.write("Packet sent...", "accent")
            self.canvas.animate_packet(self.last_path,
                                       lambda: self.log.write("Packet delivered.", "success"))

    def on_clear(self):
        self.last_path = []
        self.canvas.stop_animation()
        self.canvas.set_path([])
        self.path_label.configure(text="No route yet")
        self.delay_label.configure(text="Total delay: -")

    def on_link_clicked(self, link):
        link.blocked = not link.blocked
        self.backend.set_link_blocked(link.source, link.target, link.blocked)
        a, b = self.backend.get_device(link.source), self.backend.get_device(link.target)
        state = "blocked" if link.blocked else "unblocked"
        self.log.write(f"Link {a.name} <-> {b.name} {state}.",
                       "warning" if link.blocked else "success")
        self.canvas.refresh()
        self._update_blocked()

    def on_unblock_all(self):
        for l in self.backend.links:
            l.blocked = False
        self.canvas.refresh()
        self._update_blocked()
        self.log.write("All links unblocked.", "success")

    def _update_blocked(self):
        pairs = []
        for l in self.backend.links:
            if l.blocked:
                a, b = self.backend.get_device(l.source), self.backend.get_device(l.target)
                pairs.append(f"{a.name} <-> {b.name}")
        self.blocked_label.configure(text="\n".join(pairs) if pairs else "None")
