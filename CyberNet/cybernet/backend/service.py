from ipaddress import IPv4Address
from datetime import datetime
from .Structures.graph import Graph
from .Structures.HashTable import HashTable
from .Structures.stack import Stack
from .Structures.linkedlist import LinkedList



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
        pass

    def remove_device(self, device_id):
        pass

    def add_link(self, source_id, target_id, delay, cost):
        pass

    def remove_link(self, source_id, target_id):
        pass

    def lookup_by_ip(self, ip):
        pass

    def move_device(self, device_id, x, y):
        pass

    def execute_change(self, kind, payload, record_history=True):
        pass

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