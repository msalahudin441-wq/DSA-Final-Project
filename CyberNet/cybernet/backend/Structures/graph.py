from ..models import Device, Link
from .HashTable import HashTable
from .linkedlist import LinkedList
class Vertex:
    def __init__(self, device):
        self.device = device
        self.adjacent = LinkedList()


class Graph:
    def __init__(self):
        self.vertices = HashTable()
        self.edges = HashTable()

    def __len__(self):
        return len(self.vertices)

    # Generate a unique key for an undirected edge
    def edge_key(self, source_id, target_id):
        return min(source_id, target_id), max(source_id, target_id)

    # Validate device coordinates
    def check_position(self, x, y):
        for coordinate in (x, y):
            if type(coordinate) not in (int, float) or not 0 <= coordinate <= 1:
                raise ValueError("Coordinates must be between 0 and 1.")

    # Check whether a vertex exists
    def require_vertex(self, device_id):

        if type(device_id) is not int or device_id <= 0:
            raise ValueError("Device ID must be a positive integer.")

        vertex = self.vertices.get(device_id)

        if vertex is None:
            raise ValueError("Device does not exist.")

        return vertex

    # Add a new device
    def add_vertex(self, device):

        device_id = device.device_id

        if type(device_id) is not int or device_id <= 0:
            raise ValueError("Invalid device ID.")

        if self.vertices.contains(device_id):
            raise ValueError("Device already exists.")

        self.check_position(device.x, device.y)

        vertex = Vertex(device)

        self.vertices.put(device_id, vertex)

    # Search for a device
    def get_vertex(self, device_id):

        if type(device_id) is not int:
            return None

        vertex = self.vertices.get(device_id)

        if vertex is None:
            return None

        return vertex.device

    # Remove a device and all its connections
    def remove_vertex(self, device_id):

        vertex = self.require_vertex(device_id)

        incident_links = []

        # Copy neighbors before removing connections
        for neighbor_id in list(vertex.adjacent):

            link = self.remove_edge(device_id, neighbor_id)

            incident_links.append(link)

        self.vertices.remove(device_id)

        return vertex.device, incident_links

    # Add a connection between two devices
    def add_edge(self, link):

        source = self.require_vertex(link.source)
        target = self.require_vertex(link.target)

        # Prevent self-loops
        if link.source == link.target:
            raise ValueError("Cannot connect a device to itself.")

        key = self.edge_key(link.source, link.target)

        # Prevent duplicate connections
        if self.edges.contains(key):
            raise ValueError("Connection already exists.")

        # Validate delay
        if type(link.delay) is not int or link.delay < 0:
            raise ValueError("Invalid delay.")

        # Validate cost
        if type(link.cost) is not int or link.cost < 0:
            raise ValueError("Invalid cost.")

        # Store connection in HashTable
        self.edges.put(key, link)

        # Update both adjacency lists
        source.adjacent.append(link.target)
        target.adjacent.append(link.source)

    # Search for a connection
    def get_edge(self, source_id, target_id):

        if type(source_id) is not int or type(target_id) is not int:
            return None

        key = self.edge_key(source_id, target_id)

        return self.edges.get(key)

    # Remove a connection
    def remove_edge(self, source_id, target_id):

        source = self.require_vertex(source_id)
        target = self.require_vertex(target_id)

        key = self.edge_key(source_id, target_id)

        if not self.edges.contains(key):
            raise ValueError("Connection does not exist.")

        # Remove from both adjacency lists
        source.adjacent.remove_first(
            lambda item: item == target_id
        )

        target.adjacent.remove_first(
            lambda item: item == source_id
        )

        return self.edges.remove(key)

    # Traverse neighboring devices
    def neighbors(self, device_id):

        vertex = self.require_vertex(device_id)

        return (
            (neighbor_id, self.get_edge(device_id, neighbor_id))
            for neighbor_id in vertex.adjacent
        )

    # Traverse all devices
    def iter_vertices(self):

        for key, vertex in self.vertices.items():
            yield vertex.device

    # Traverse all connections
    def iter_edges(self):

        for key, link in self.edges.items():
            yield link

    # Update device position on canvas
    def set_vertex_position(self, device_id, x, y):

        vertex = self.require_vertex(device_id)

        self.check_position(x, y)

        vertex.device.x = x
        vertex.device.y = y