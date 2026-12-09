"""
network_builder_screen.py
-------------------------
Create devices and connect them. Devices can be dragged on the canvas.

Backend hooks used here (see backend/service.py):
    add_device, remove_device, add_link, lookup_by_ip,
    undo_last_change, minimum_spanning_tree
"""

import customtkinter as ctk

from cybernet import theme
from cybernet.components.buttons import danger_button, ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo, LabeledEntry
from cybernet.components.log_panel import LogPanel
from cybernet.components.network_canvas import NetworkCanvas
from cybernet.screens.base_screen import BaseScreen


class NetworkBuilderScreen(BaseScreen):
    TITLE = "Network Builder"
    SUBTITLE = "Add devices, connect them and set delay and cost. Drag nodes to rearrange."

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        # ----- canvas -----
        canvas_card = Card(self, "Network Canvas")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(theme.PAD, 8), pady=(0, theme.PAD))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.canvas = NetworkCanvas(canvas_card.body, draggable=True)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.on_node_click = self.on_node_clicked
        self.log = LogPanel(canvas_card.body, height=90)
        self.log.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        # ----- side panel -----
        side = self.make_side_panel()
        side.grid(row=0, column=1, sticky="ns", padx=(0, theme.PAD - 6), pady=(0, theme.PAD))

        # Add device
        add = Card(side, "Add Device")
        add.pack(fill="x", pady=(0, 10))
        self.name_in = LabeledEntry(add.body, "Device name", "e.g. PC-Lab-3")
        self.name_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.type_in = LabeledCombo(add.body, "Device type", theme.DEVICE_TYPES)
        self.type_in.grid(row=1, column=0, sticky="ew", pady=3)
        self.ip_in = LabeledEntry(add.body, "Virtual IP address", "192.168.0.10")
        self.ip_in.grid(row=2, column=0, sticky="ew", pady=3)
        primary_button(add.body, "Add Device", self.on_add_device
                       ).grid(row=3, column=0, sticky="ew", pady=(8, 0))

        # Add connection
        link = Card(side, "Add Connection")
        link.pack(fill="x", pady=(0, 10))
        self.src_in = LabeledCombo(link.body, "From", [])
        self.src_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.dst_in = LabeledCombo(link.body, "To", [])
        self.dst_in.grid(row=1, column=0, sticky="ew", pady=3)
        nums = self.two_columns(link.body)
        nums.grid(row=2, column=0, sticky="ew", pady=3)
        self.delay_in = LabeledEntry(nums, "Delay (ms)", "10")
        self.delay_in.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.cost_in = LabeledEntry(nums, "Cost", "1")
        self.cost_in.grid(row=0, column=1, sticky="ew", padx=(4, 0))
        primary_button(link.body, "Connect Devices", self.on_add_link
                       ).grid(row=3, column=0, sticky="ew", pady=(8, 0))

        # Selected device / tools
        tools = Card(side, "Tools")
        tools.pack(fill="x", pady=(0, 10))
        self.selected_label = ctk.CTkLabel(tools.body, text="Selected: none",
                                           font=theme.FONT_SMALL, text_color=theme.TEXT_MUTED,
                                           anchor="w")
        self.selected_label.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        danger_button(tools.body, "Delete Selected Device", self.on_delete_device
                      ).grid(row=1, column=0, sticky="ew", pady=3)
        ghost_button(tools.body, "Undo Last Change", self.on_undo
                     ).grid(row=2, column=0, sticky="ew", pady=3)
        self.ip_search = LabeledEntry(tools.body, "Find device by IP (Hash Table)", "192.168.1.10")
        self.ip_search.grid(row=3, column=0, sticky="ew", pady=(8, 3))
        ghost_button(tools.body, "Lookup IP", self.on_lookup_ip
                     ).grid(row=4, column=0, sticky="ew", pady=3)
        self.mst_algo = LabeledCombo(tools.body, "Minimum spanning tree", ["Prim", "Kruskal"])
        self.mst_algo.grid(row=5, column=0, sticky="ew", pady=(8, 3))
        ghost_button(tools.body, "Show Minimum Spanning Tree", self.on_mst
                     ).grid(row=6, column=0, sticky="ew", pady=3)
        ghost_button(tools.body, "Clear Highlights", self.canvas.clear_highlights
                     ).grid(row=7, column=0, sticky="ew", pady=3)

        self.selected_id = None

    # ------------------------------------------------------------------
    def on_show(self):
        self.reload()

    def reload(self):
        """Redraw canvas and refresh the device drop-downs."""
        b = self.backend
        self.canvas.set_graph(b.devices, b.links)
        names = [d.name for d in b.devices]
        self.src_in.set_values(names)
        self.dst_in.set_values(names[1:] + names[:1])

    def on_node_clicked(self, device):
        self.selected_id = device.device_id
        self.canvas.set_selected(device.device_id)
        self.selected_label.configure(
            text=f"Selected: {device.name}  ({device.device_type}, {device.ip})")

    # ---- button callbacks (they call the backend, then refresh the UI) ----
    def on_add_device(self):
        name, ip = self.name_in.get(), self.ip_in.get()
        if not name or not ip:
            self.log.write("Enter a device name and IP address.", "warning")
            return
        if self.backend.lookup_by_ip(ip):
            self.log.write(f"IP {ip} is already used.", "warning")
            return
        self.backend.add_device(name, self.type_in.get(), ip)
        self.log.write(f"Added {self.type_in.get()} '{name}' ({ip}).", "success")
        self.name_in.clear()
        self.ip_in.clear()
        self.reload()

    def on_add_link(self):
        a = self.backend.get_device_by_name(self.src_in.get())
        b = self.backend.get_device_by_name(self.dst_in.get())
        if not a or not b or a.device_id == b.device_id:
            self.log.write("Choose two different devices.", "warning")
            return
        try:
            delay = int(self.delay_in.get() or 10)
            cost = int(self.cost_in.get() or 1)
        except ValueError:
            self.log.write("Delay and cost must be whole numbers.", "warning")
            return
        self.backend.add_link(a.device_id, b.device_id, delay, cost)
        self.log.write(f"Connected {a.name} <-> {b.name} ({delay} ms, cost {cost}).", "success")
        self.reload()

    def on_delete_device(self):
        d = self.backend.get_device(self.selected_id)
        if not d:
            self.log.write("Click a device on the canvas first.", "warning")
            return
        self.backend.remove_device(d.device_id)
        self.log.write(f"Deleted device '{d.name}'.", "danger")
        self.selected_id = None
        self.selected_label.configure(text="Selected: none")
        self.canvas.selected_id = None
        self.reload()

    def on_undo(self):
        self.log.write(self.backend.undo_last_change(), "info")

    def on_lookup_ip(self):
        device = self.backend.lookup_by_ip(self.ip_search.get())
        if device:
            self.on_node_clicked(device)
            self.log.write(f"IP found: {device.name} ({device.device_type}).", "success")
        else:
            self.log.write("No device with that IP address.", "warning")

    def on_mst(self):
        links, total = self.backend.minimum_spanning_tree(self.mst_algo.get())
        if not links:
            self.log.write(f"{self.mst_algo.get()} MST: backend not connected yet.", "info")
            return
        self.canvas.set_highlight_links([(l.source, l.target) for l in links])
        self.log.write(f"{self.mst_algo.get()} MST total cost: {total}", "accent")
