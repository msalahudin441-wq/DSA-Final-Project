from ipaddress import IPv4Address
from datetime import datetime
from .Structures.graph import Graph
from .Structures.HashTable import HashTable
from .Structures.stack import Stack
from .Structures.linkedlist import LinkedList
from .models import Device
from .models import Link
import math
from .models import UndoAction
from dataclasses import replace



class BackendService:

    def __init__(self):
        self.graph = Graph()
        self.ip_index = HashTable()
        self.history = Stack()
        self.next_id = 1
        self.alerts = []
        self.event_log = LinkedList()

    @property
    def devices(self):
        return list(self.graph.iter_vertices())

    @property
    def links(self):
        return list(self.graph.iter_edges())

    def get_device(self, device_id):
        return self.graph.get_vertex(device_id)

    def get_device_by_name(self, name):
        wanted = name.strip().casefold()
        for device in self.devices:
            if device.name.strip().casefold() == wanted :
                return device
        return None

    def record_event(self,text):
        self.event_log.append((datetime.now(), text))

    # Input Validations - Salahudin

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

        valid_types = ("Computer", "Server", "Router", "Firewall")

        if device_type not in valid_types:
            raise ValueError("Unsupported device type.")

        ip = self.normalize_ip(ip)

        if self.ip_index.contains(ip):
            raise ValueError("IP address already in use.")

        return name, device_type, ip

    def validate_link_input(self, delay, cost):

        def number(value):

            if isinstance(value, str) and value.strip().isdecimal():
                value = int(value.strip())

            if type(value) is not int or value < 0:
                raise ValueError(
                    "Delay and cost must be nonnegative integers."
                )

            return value

        return number(delay), number(cost)

    # Network Builder - Awais

    def add_device(self, name, device_type, ip):
        name,device_type,ip = self.validate_device_input(name,device_type,ip)
        index = self.next_id - 1
        x = 0.1 + (index % 5) * 0.2
        y = 0.15 + (index // 5 % 4) * 0.23
        device = Device(self.next_id,name,device_type,ip,x,y)
        self.graph.add_vertex(device)
        self.ip_index.put(device.ip,device.device_id)
        self.next_id += 1
        self.record_event(f"Added device {device.name}")
        return device


    def remove_device(self, device_id):
        d = self.get_device(device_id)
        if d is None:
            raise ValueError("device doesn't exist")
        removed_device,removed_links = self.graph.remove_vertex(device_id)
        self.ip_index.remove(d.ip)
        self.record_event(f"{d.name} is removed")
        return removed_device,removed_links

    def add_link(self, source_id, target_id, delay, cost):
        d ,c = self.validate_link_input(delay,cost)
        s = self.get_device(source_id)
        t = self.get_device(target_id)
        link = Link(source_id,target_id,d,c,False)
        self.graph.add_edge(link)
        self.record_event(f"Added a link between {s.name} and {t.name}")
        return link


    def remove_link(self, source_id, target_id):
        
        s = self.get_device(source_id)
        t = self.get_device(target_id)
        if s is None or t is None:
            raise ValueError("Source or target device does not exist")
        removed_link = self.graph.remove_edge(source_id,target_id)
        self.record_event(f"Link removed between {s.name} and {t.name}")
        return removed_link

    def lookup_by_ip(self, ip):
        ipa = self.normalize_ip(ip)
        device_id = self.ip_index.get(ipa)
        return self.get_device(device_id)

    def move_device(self, device_id, x, y):
        d = self.get_device(device_id)
        if d is None:
            raise ValueError("device doesn't exist")
        
        if (
        type(x) not in (int, float)
        or type(y) not in (int, float)
        or not math.isfinite(x)
        or not math.isfinite(y)
        or not (0 <= x <= 1)
        or not (0 <= y <= 1)
    ):
            raise ValueError("Coordinates must be finite numbers between 0 and 1")
        previous_coords = (d.x,d.y)
        if previous_coords == (x, y):
            return None
        self.graph.set_vertex_position(device_id, x, y)
        self.record_event(f"{d.name} moved from {previous_coords} to ({x},{y})")

    def execute_change(self, kind, payload, record_history=True):
        if kind == "add_device":
            device = payload["device"]
            if self.ip_index.contains(device.ip):
                raise ValueError("Device already exists")
            self.graph.add_vertex(device)
            try:
                self.ip_index.put(device.ip,device.device_id)
            except Exception:
                self.graph.remove_vertex(device.device_id)
                raise
            inverse = UndoAction(
                kind="remove_device",
                payload={"device_id": device.device_id}
            )
            if record_history:
                self.history.push(inverse)
            return device
        elif kind == "remove_device":
            device_id = payload["device_id"]
            device = self.get_device(device_id)
            if device is None:
                raise ValueError("Device does not exist")
            saved_device = replace(device)
            removed_device,removed_links=self.graph.remove_vertex(device)
            try:
                self.ip_index.remove(device.ip)
            except Exception:
                self.graph.add_vertex(removed_device)
                for link in removed_links:
                    self.graph.add_edge(link)
                raise
            inverse = UndoAction(
                kind="reinsert_device",
                payload={"device:":saved_device,"links":[replace(link) for link in removed_links]}
            )
            if record_history:
                self.history.push(inverse)

            return removed_device, removed_links
        elif kind == "reinsert_device":
            pass
        
        else:

            raise ValueError("Unknown change operation")


    def undo_last_change(self):
        pass

    def build_mst_snapshot(self):
        pass

    def minimum_spanning_tree(self, algorithm="Prim"):
        pass

    # Threat Simulation

    def simulate_infection(self, start_id, rules=None):
        pass

    def traverse_dfs(self, start_id):
        pass

    # Defence Analysis

    def isolate_device(self, device_id):
        pass

    def restore_device(self, device_id):
        pass

    def check_connectivity(self):
        pass

    # Packet Routing

    def find_shortest_path(self, source_id, target_id):
        pass

    def find_alternative_path(self, source_id, target_id, blocked_links):
        pass

    def set_link_blocked(self, source_id, target_id, blocked):
        pass

    # Security Alerts

    def generate_alert(self):
        pass

    def process_next_alert(self):
        pass

    def sort_alerts(self, algorithm="Merge Sort"):
        pass

    # Algorithm Laboratory

    def build_bst(self, values):
        pass

    def build_red_black_tree(self, values):
        pass

    def traverse_tree(self, order):
        pass

    def run_benchmark(self, category, dataset_size):
        pass