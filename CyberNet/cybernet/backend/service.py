from dataclasses import replace
from datetime import datetime
from ipaddress import IPv4Address
from random import choice

from .models import Alert, Device, Link, PacketResult, UndoAction
from .Structures.graph import Graph
from .Structures.HashTable import HashTable
from .Structures.linkedlist import LinkedList
from .Structures.maxHeap import MaxHeap
from .Structures.bst import BST
from .Structures.red_black_tree import RedBlackTree
from .Structures.queue import Queue
from .Structures.stack import Stack
from .algorithms.MST import kruskal_mst, prim_mst
from .algorithms.dijkstra import dijkstra
from .algorithms import benchmark
from .algorithms.sorting import sort_items
from .algorithms.traversal import bfs_levels, components, dfs_order


class BackendService:
    def __init__(self):
        self.graph = Graph()
        self.ip_index = HashTable()
        self.history = Stack()
        self.next_id = 1
        self.event_log = LinkedList()
        self.event_index = RedBlackTree()
        self.next_event_id = 1
        self.tree = BST()

        self._before_isolation = HashTable()
        self._before_infection = HashTable()
        self._simulation_id = 0
        self.packet_queue = Queue()

        self.alerts = []
        self._alerts_by_id = HashTable()
        self._pending = MaxHeap()
        self._next_alert_id = 1

    @property
    def devices(self):
        return list(self.graph.iter_vertices())

    @property
    def links(self):
        return list(self.graph.iter_edges())

    def get_device(self, device_id):
        return self.graph.get_vertex(device_id)

    def get_device_by_name(self, name):
        if not isinstance(name, str):
            return None
        wanted = name.strip().casefold()
        for device in self.graph.iter_vertices():
            if device.name.casefold() == wanted:
                return device
        return None

    def record_event(self, text):
        event_id = self.next_event_id
        event = (event_id, datetime.now(), text)
        self.event_log.append(event)
        self.event_index.insert(event_id, event)
        self.next_event_id += 1
        return event_id

    def get_event(self, event_id):
        return self.event_index.get(event_id)

    def normalize_ip(self, ip):
        if not isinstance(ip, str):
            raise ValueError("Enter an IPv4 address.")
        try:
            return str(IPv4Address(ip.strip()))
        except ValueError:
            raise ValueError("Invalid IPv4 address.") from None

    def validate_device_input(self, name, device_type, ip):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Enter a device name.")
        name = name.strip()
        if self.get_device_by_name(name) is not None:
            raise ValueError("Device name already exists.")
        if not isinstance(device_type, str):
            raise ValueError("Choose a device type.")
        device_type = device_type.strip()
        if device_type not in ("Computer", "Server", "Router", "Firewall"):
            raise ValueError("Unsupported device type.")
        ip = self.normalize_ip(ip)
        if self.ip_index.contains(ip):
            raise ValueError("IP address already in use.")
        return name, device_type, ip

    def validate_link_input(self, delay, cost):
        if isinstance(delay, str) and delay.strip().isdecimal():
            delay = int(delay.strip())

        if isinstance(cost, str) and cost.strip().isdecimal():
            cost = int(cost.strip())

        if type(delay) is not int or delay < 0:
            raise ValueError("Delay must be a nonnegative integer.")

        if type(cost) is not int or cost < 0:
            raise ValueError("Cost must be a nonnegative integer.")

        return delay, cost

    def _free_position(self):
        occupied = []
        for device in self.devices:
            occupied.append((device.x, device.y))

        positions = [(0.15, 0.47), (0.49, 0.16), (0.49, 0.78), (0.84, 0.47),
                     (0.14, 0.13), (0.85, 0.13), (0.14, 0.80), (0.85, 0.80),
                     (0.50, 0.47), (0.32, 0.31), (0.68, 0.31), (0.32, 0.65),
                     (0.68, 0.65), (0.32, 0.87), (0.68, 0.87)]
        for position in positions:
            if position not in occupied:
                return position

        rows = 4
        while True:
            for row in range(rows):
                y = 0.15 + 0.69 * row / (rows - 1)
                for column in range(5):
                    x = 0.1 + 0.2 * column
                    if (x, y) not in occupied:
                        return x, y
            rows = 2 * rows - 1

    def add_device(self, name, device_type, ip, x=None, y=None):
        if x is None and y is None:
            x, y = self._free_position()
        device = Device(self.next_id, name, device_type, ip, x, y)
        return self.execute_change("add_device", {"device": device})

    def place_device(self, device_type, x, y, name="", ip=""):
        if not name.strip():
            number = 1
            name = f"{device_type}-{number}"
            while self.get_device_by_name(name) is not None:
                number += 1
                name = f"{device_type}-{number}"

        if not ip.strip():
            number = 1
            ip = "10.0.0.1"
            while self.ip_index.contains(ip):
                number += 1
                subnet = (number - 1) // 254
                host = (number - 1) % 254 + 1
                ip = f"10.{subnet // 256}.{subnet % 256}.{host}"

        return self.add_device(name, device_type, ip, x, y)

    def remove_device(self, device_id):
        return self.execute_change("remove_device", {"device_id": device_id})

    def add_link(self, source_id, target_id, delay, cost):
        link = Link(source_id, target_id, delay, cost)
        return self.execute_change("add_link", {"link": link})

    def remove_link(self, source_id, target_id):
        payload = {"source_id": source_id, "target_id": target_id}
        return self.execute_change("remove_link", payload)

    def lookup_by_ip(self, ip):
        ip = self.normalize_ip(ip)
        device_id = self.ip_index.get(ip)
        return self.get_device(device_id)

    def move_device(self, device_id, x, y):
        payload = {"device_id": device_id, "x": x, "y": y}
        self.execute_change("move_device", payload)

    def _insert_device(self, device, links):
        name, device_type, ip = self.validate_device_input(
            device.name, device.device_type, device.ip
        )
        device.name = name
        device.device_type = device_type
        device.ip = ip
        device_id = device.device_id

        self.graph.add_vertex(device)
        try:
            self.ip_index.put(ip, device_id)
            for link in links:
                if link.source != device_id and link.target != device_id:
                    raise ValueError("Link does not belong to this device.")
                self.graph.add_edge(replace(link))

        except Exception:
            self.graph.remove_vertex(device_id)
            if self.ip_index.contains(ip):
                self.ip_index.remove(ip)
            raise

        if device_id >= self.next_id:
            self.next_id = device_id + 1

    def execute_change(self, kind, payload, record_history=True):
        if kind == "add_device":
            device = replace(payload["device"])
            self._insert_device(device, [])

            inverse = UndoAction("remove_device", {"device_id": device.device_id})
            message = f"Added device {device.name}"
            result = device

        elif kind == "remove_device":
            device_id = payload["device_id"]
            device = self.get_device(device_id)
            if device is None:
                raise ValueError("Device does not exist.")
            if self.ip_index.get(device.ip) != device_id:
                raise ValueError("Incorrect IP index.")

            removed_device, removed_links = self.graph.remove_vertex(device_id)
            self.ip_index.remove(device.ip)

            saved_links = []
            for link in removed_links:
                saved_links.append(replace(link))

            saved = {
                "device": replace(removed_device),
                "links": saved_links,
                "simulation_id": self._simulation_id
            }

            if self._before_isolation.contains(device_id):
                saved["before_isolation"] = self._before_isolation.remove(device_id)
            if self._before_infection.contains(device_id):
                saved["before_infection"] = self._before_infection.remove(device_id)

            inverse = UndoAction("reinsert_device", saved)
            message = f"Removed device {device.name}"
            result = removed_device, removed_links

        elif kind == "reinsert_device":
            device = replace(payload["device"])
            device_id = device.device_id
            self._insert_device(device, payload["links"])

            if "before_isolation" in payload:
                self._before_isolation.put(device_id, payload["before_isolation"])

            if "before_infection" in payload:
                old_state = payload["before_infection"]
                if payload.get("simulation_id") == self._simulation_id:
                    self._before_infection.put(device_id, old_state)
                elif device.state == "isolated":
                    self._before_isolation.put(device_id, old_state)
                else:
                    device.state = old_state

            inverse = UndoAction("remove_device", {"device_id": device_id})
            message = f"Restored device {device.name}"
            result = device

        elif kind == "add_link":
            link = replace(payload["link"])
            delay, cost = self.validate_link_input(link.delay, link.cost)
            link.delay = delay
            link.cost = cost
            self.graph.add_edge(link)

            source = self.get_device(link.source)
            target = self.get_device(link.target)
            saved = {"source_id": link.source, "target_id": link.target}
            inverse = UndoAction("remove_link", saved)
            message = f"Added a link between {source.name} and {target.name}"
            result = link

        elif kind == "remove_link":
            source_id = payload["source_id"]
            target_id = payload["target_id"]
            removed_link = self.graph.remove_edge(source_id, target_id)

            source = self.get_device(source_id)
            target = self.get_device(target_id)
            inverse = UndoAction("add_link", {"link": replace(removed_link)})
            message = f"Link removed between {source.name} and {target.name}"
            result = removed_link

        elif kind == "move_device":
            device_id = payload["device_id"]
            x = payload["x"]
            y = payload["y"]

            device = self.get_device(device_id)
            if device is None:
                raise ValueError("Device does not exist.")

            self.graph.check_position(x, y)
            old_x = device.x
            old_y = device.y
            if old_x == x and old_y == y:
                return None

            self.graph.set_vertex_position(device_id, x, y)
            saved = {"device_id": device_id, "x": old_x, "y": old_y}
            inverse = UndoAction("move_device", saved)
            message = f"{device.name} moved from ({old_x}, {old_y}) to ({x}, {y})"
            result = None

        else:
            raise ValueError("Unknown change operation.")

        if record_history:
            self.history.push(inverse)

        if kind != "move_device":
            self.cancel_pending_packets()

        self.record_event(message)
        return result

    def undo_last_change(self):
        if self.history.is_empty():
            return "Nothing to undo."

        action = self.history.peek()
        self.execute_change(action.kind, action.payload, record_history=False)
        self.history.pop()

        if action.kind == "remove_device":
            return "Undid device addition."
        elif action.kind == "reinsert_device":
            return "Restored the deleted device and its links."
        elif action.kind == "add_link":
            return "Restored the deleted link."
        elif action.kind == "remove_link":
            return "Undid link addition."
        else:
            return "Restored the previous device position."

    def active_snapshot(self, extra_blocked=()):
        snapshot = Graph()
        blocked = HashTable()

        for source_id, target_id in extra_blocked:
            if type(source_id) is not int or type(target_id) is not int:
                raise ValueError("Invalid device IDs.")
            key = self.graph.edge_key(source_id, target_id)
            blocked.put(key, True)

        for device in self.devices:
            if device.state != "isolated":
                snapshot.add_vertex(replace(device))

        for link in self.links:
            key = self.graph.edge_key(link.source, link.target)
            if link.blocked or blocked.contains(key):
                continue

            source = snapshot.get_vertex(link.source)
            target = snapshot.get_vertex(link.target)
            if source is not None and target is not None:
                snapshot.add_edge(replace(link))

        return snapshot

    def build_mst_snapshot(self):
        return self.active_snapshot()

    def minimum_spanning_tree(self, algorithm="Prim"):
        if algorithm == "Prim":
            return prim_mst(self.build_mst_snapshot())
        if algorithm == "Kruskal":
            return kruskal_mst(self.build_mst_snapshot())
        raise ValueError("Choose Prim or Kruskal.")

    def simulate_infection(self, start_id, rules=None):
        return bfs_levels(self.graph, start_id, rules)

    def traverse_dfs(self, start_id, rules=None):
        return dfs_order(self.graph, start_id, rules)

    def apply_infection_step(self, ids):
        changed = []
        for device_id in ids:
            device = self.get_device(device_id)
            if device is None or device.state in ("isolated", "infected"):
                continue
            self._before_infection.put(device_id, device.state)
            device.state = "infected"
            changed.append(device_id)
        if len(changed) > 0:
            self.record_event(f"Simulated infection reached device IDs {changed}")
        return changed

    def reset_infection(self):
        for device_id, prior in self._before_infection.items():
            device = self.get_device(device_id)
            if device is None:
                continue
            if device.state == "isolated":
                self._before_isolation.put(device_id, prior)
            elif device.state == "infected":
                device.state = prior
        self._before_infection = HashTable()
        self._simulation_id += 1
        self.record_event("Reset the infection simulation")

    def isolate_device(self, device_id):
        device = self.graph.require_vertex(device_id).device
        if device.state != "isolated":
            self._before_isolation.put(device_id, device.state)
            device.state = "isolated"
            self.cancel_pending_packets()
            self.record_event(f"Isolated {device.name}")
        return device

    def restore_device(self, device_id):
        device = self.graph.require_vertex(device_id).device
        if device.state == "isolated":
            device.state = "healthy"
            if self._before_isolation.contains(device_id):
                device.state = self._before_isolation.remove(device_id)
            self.cancel_pending_packets()
            self.record_event(f"Restored {device.name} to {device.state}")
        return device

    def check_connectivity(self):
        return components(self.active_snapshot())

    def find_shortest_path(self, source_id, target_id):
        return self._route(source_id, target_id, ())

    def find_alternative_path(self, source_id, target_id, blocked_links):
        return self._route(source_id, target_id, blocked_links)

    def _route(self, source_id, target_id, extra_blocked):
        source = self.graph.require_vertex(source_id).device
        target = self.graph.require_vertex(target_id).device
        if source.state == "isolated" or target.state == "isolated":
            result = PacketResult(message="The source or destination is isolated.")
        else:
            graph = self.active_snapshot(extra_blocked)
            path, delay = dijkstra(graph, source_id, target_id)
            if len(path) > 0:
                result = PacketResult(path, delay, True, "Lowest-delay path found")
            else:
                result = PacketResult(message="No available route between the devices.")
        self.record_event(f"Route {source.name} to {target.name}: {result.message}")
        return result

    def set_link_blocked(self, source_id, target_id, blocked):
        if type(blocked) is not bool:
            raise ValueError("Blocked must be True or False.")
        link = self.graph.get_edge(source_id, target_id)
        if link is None:
            raise ValueError("Connection does not exist.")
        if link.blocked != blocked:
            link.blocked = blocked
            self.cancel_pending_packets()
            if blocked:
                state = "Blocked"
            else:
                state = "Unblocked"
            self.record_event(f"{state} link {source_id} to {target_id}")
        return link

    def enqueue_packet(self, source_id, target_id):
        self.graph.require_vertex(source_id)
        self.graph.require_vertex(target_id)
        self.packet_queue.enqueue((source_id, target_id))
        self.record_event(f"Queued packet from {source_id} to {target_id}")

    def dequeue_packet(self):
        if self.packet_queue.is_empty():
            return None
        return self.packet_queue.dequeue()

    def cancel_pending_packets(self):
        count = len(self.packet_queue)
        if count > 0:
            self.packet_queue = Queue()
            self.record_event(f"Cancelled {count} queued packet(s)")
        return count

    def generate_alert(self):
        severity, priority, message = choice([
            ("Critical", 1, "Simulated infection detected"),
            ("High", 2, "Repeated access failures"),
            ("Medium", 3, "Unusual traffic volume"),
            ("Low", 4, "Device status changed"),
        ])
        devices = self.devices
        if len(devices) == 0:
            source = "System"
        else:
            device = choice(devices)
            source = device.name

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        alert = Alert(self._next_alert_id, severity, priority, source, message, timestamp)
        self._next_alert_id += 1
        self.alerts.append(alert)
        self._alerts_by_id.put(alert.alert_id, alert)
        self._pending.push((-priority, -alert.alert_id))
        self.record_event(f"Generated {severity} alert #{alert.alert_id} from {source}")
        return alert

    def process_next_alert(self):
        if self._pending.is_empty():
            return None
        _, negative_id = self._pending.pop()
        alert_id = -negative_id
        alert = self._alerts_by_id.get(alert_id)
        alert.status = "Processed"
        self.record_event(f"Processed {alert.severity} alert #{alert_id}")
        return alert

    def sort_alerts(self, algorithm="Merge Sort"):
        ordered, _ = sort_items(
            self.alerts, algorithm, key=lambda alert: (alert.priority, alert.alert_id)
        )
        return ordered

    def build_bst(self, values):
        return self._build_tree(BST(), values)

    def build_red_black_tree(self, values):
        return self._build_tree(RedBlackTree(), values)

    def _build_tree(self, tree, values):
        for value in values:
            if type(value) is not int:
                raise ValueError("Enter integers only.")
            tree.insert(value)
        self.tree = tree
        return tree.to_dict()

    def traverse_tree(self, order):
        return self.tree.traverse(order.lower())

    def search_tree(self, key):
        return self.tree.search(key)

    def run_benchmark(self, category, dataset_size):
        return benchmark.run(category, dataset_size)
