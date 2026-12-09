"""
service.py
----------
BackendService is the ONLY class the UI talks to.

Right now every method is a placeholder that returns fake / sample results
so the screens can be demonstrated. Later, replace each method body with
calls to your own DSA classes (Graph, Queue, Stack, MinHeap, BST, ...).

Search for  TODO(backend)  to find every place that needs real code.
The method names, arguments and return types should stay the same so
no screen has to change.
"""

import random

from cybernet.backend.models import PacketResult, BenchmarkResult
from cybernet.data import sample_data


class BackendService:
    def __init__(self):
        # The UI reads these lists. Later they can be built from your Graph.
        self.devices = sample_data.get_sample_devices()
        self.links = sample_data.get_sample_links()
        self.alerts = sample_data.get_sample_alerts()
        self._next_device_id = max(d.device_id for d in self.devices) + 1

    # ------------------------------------------------------------------
    # Helpers (simple lookups, not algorithms)
    # ------------------------------------------------------------------
    def get_device(self, device_id):
        for d in self.devices:
            if d.device_id == device_id:
                return d
        return None

    def get_device_by_name(self, name):
        for d in self.devices:
            if d.name == name:
                return d
        return None

    # ------------------------------------------------------------------
    # Network Builder
    # ------------------------------------------------------------------
    def add_device(self, name, device_type, ip):
        """TODO(backend): insert vertex into Graph + Hash Table (IP -> device)."""
        from cybernet.backend.models import Device
        device = Device(self._next_device_id, name, device_type, ip,
                        random.uniform(0.1, 0.9), random.uniform(0.1, 0.9))
        self._next_device_id += 1
        self.devices.append(device)
        return device

    def remove_device(self, device_id):
        """TODO(backend): remove vertex and its edges from Graph."""
        self.devices = [d for d in self.devices if d.device_id != device_id]
        self.links = [l for l in self.links
                      if l.source != device_id and l.target != device_id]

    def add_link(self, source_id, target_id, delay, cost):
        """TODO(backend): add weighted edge to Graph (Linked List adjacency)."""
        from cybernet.backend.models import Link
        link = Link(source_id, target_id, delay, cost)
        self.links.append(link)
        return link

    def lookup_by_ip(self, ip):
        """TODO(backend): Hash Table lookup. Returns Device or None."""
        for d in self.devices:
            if d.ip == ip:
                return d
        return None

    def undo_last_change(self):
        """TODO(backend): pop last action from the undo Stack."""
        return "Undo is not implemented yet (placeholder for Stack)."

    def minimum_spanning_tree(self, algorithm="Prim"):
        """TODO(backend): Prim / Kruskal. Return (list of Link, total_cost)."""
        return [], 0

    # ------------------------------------------------------------------
    # Threat Simulation
    # ------------------------------------------------------------------
    def simulate_infection(self, start_id, rules=None):
        """TODO(backend): BFS with a Queue.
        Return a list of 'steps'. Each step is a list of device_ids that
        became infected at that step, e.g. [[3], [1, 4], [5]].
        """
        # Placeholder: pretend the infection reaches two random neighbours.
        others = [d.device_id for d in self.devices if d.device_id != start_id]
        random.shuffle(others)
        return [[start_id], others[:2], others[2:4]]

    def traverse_dfs(self, start_id):
        """TODO(backend): DFS with a Stack. Return visit order (list of ids)."""
        return [d.device_id for d in self.devices][:6]

    # ------------------------------------------------------------------
    # Defence Analysis
    # ------------------------------------------------------------------
    def isolate_device(self, device_id):
        """TODO(backend): mark vertex isolated (ignore its edges)."""
        d = self.get_device(device_id)
        if d:
            d.state = "isolated"

    def restore_device(self, device_id):
        d = self.get_device(device_id)
        if d:
            d.state = "healthy"

    def check_connectivity(self):
        """TODO(backend): BFS/DFS connected components on non-isolated devices.
        Return a list of components, each a list of device_ids."""
        healthy = [d.device_id for d in self.devices if d.state != "isolated"]
        return [healthy]

    # ------------------------------------------------------------------
    # Packet Routing
    # ------------------------------------------------------------------
    def find_shortest_path(self, source_id, target_id):
        """TODO(backend): Dijkstra with a Min Heap. Return PacketResult."""
        path = [source_id, 1, target_id] if source_id != target_id else [source_id]
        return PacketResult(path=path, total_delay=25, found=True,
                            message="Placeholder route (Dijkstra not implemented)")

    def find_alternative_path(self, source_id, target_id, blocked_links):
        """TODO(backend): Dijkstra again, ignoring blocked links."""
        return PacketResult(path=[source_id, 8, target_id], total_delay=40,
                            found=True, message="Placeholder alternative route")

    def set_link_blocked(self, source_id, target_id, blocked):
        for l in self.links:
            if {l.source, l.target} == {source_id, target_id}:
                l.blocked = blocked

    # ------------------------------------------------------------------
    # Security Alerts
    # ------------------------------------------------------------------
    def generate_alert(self):
        """TODO(backend): create alert and push into Max Heap (priority queue)."""
        from cybernet.backend.models import Alert
        sev = random.choice(["Critical", "High", "Medium", "Low"])
        pr = {"Critical": 1, "High": 2, "Medium": 3, "Low": 4}[sev]
        dev = random.choice(self.devices)
        alert = Alert(len(self.alerts) + 1, sev, pr, dev.name,
                      "Simulated security event", "11:00:00")
        self.alerts.append(alert)
        return alert

    def process_next_alert(self):
        """TODO(backend): pop highest severity alert from the heap."""
        for a in sorted(self.alerts, key=lambda a: a.priority):
            if a.status == "Pending":
                a.status = "Processed"
                return a
        return None

    def sort_alerts(self, algorithm="Merge Sort"):
        """TODO(backend): sort alerts by severity with the chosen algorithm."""
        return sorted(self.alerts, key=lambda a: a.priority)

    # ------------------------------------------------------------------
    # Algorithm Laboratory
    # ------------------------------------------------------------------
    def build_bst(self, values):
        """TODO(backend): build a BST. Return a nested dict tree:
        {"value": 50, "left": {...} or None, "right": {...} or None}
        (for Red-Black also add "color": "red" / "black")."""
        return _placeholder_tree(values, red_black=False)

    def build_red_black_tree(self, values):
        """TODO(backend): build a Red-Black tree (same dict format + color)."""
        return _placeholder_tree(values, red_black=True)

    def traverse_tree(self, order):
        """TODO(backend): inorder / preorder / postorder of the BST.
        Return a list of values."""
        return [20, 30, 35, 40, 45, 50, 60, 65, 70, 80]

    def run_benchmark(self, category, dataset_size):
        """TODO(backend): run each algorithm of the category on the same
        data and measure time + operation count. Return list[BenchmarkResult]."""
        rows = sample_data.get_sample_benchmarks().get(category, [])
        return [BenchmarkResult(n, t, ops) for n, t, ops in rows]


def _placeholder_tree(values, red_black):
    """Builds a plain (unbalanced) tree ONLY so the canvas has something to show.
    This is NOT the real BST / Red-Black implementation."""
    root = None

    def insert(node, v):
        if node is None:
            return {"value": v, "left": None, "right": None,
                    "color": "black" if red_black else None}
        if v < node["value"]:
            node["left"] = insert(node["left"], v)
        else:
            node["right"] = insert(node["right"], v)
        return node

    for i, v in enumerate(values):
        root = insert(root, v)

    if red_black:  # fake colouring by depth just for display
        def paint(n, depth):
            if n:
                n["color"] = "black" if depth % 2 == 0 else "red"
                paint(n["left"], depth + 1)
                paint(n["right"], depth + 1)
        paint(root, 0)
    return root
