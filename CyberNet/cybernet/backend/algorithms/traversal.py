from ..Structures.queue import Queue
from ..Structures.stack import Stack
from ..Structures.HashTable import HashTable


def bfs_levels(graph, start_device_id, rules=None, counter=None):

    if rules is None:
        rules = ["Routers pass infection on"]

    block_firewalls = "Firewalls block infection" in rules
    forward_routers = "Routers pass infection on" in rules
    servers_first = "Servers are more vulnerable" in rules

    # Validate starting device
    start = graph.get_vertex(start_device_id)

    if start is None:
        raise ValueError("Starting device does not exist.")

    if start.state == "isolated":
        raise ValueError("Starting device is isolated.")

    if block_firewalls and start.device_type == "Firewall":
        raise ValueError("A protected firewall cannot be the starting device.")

    # Initialize BFS
    visited = HashTable()
    queue = Queue()
    levels = []

    visited.put(start_device_id, True)
    queue.enqueue(start_device_id)

    while not queue.is_empty():

        level_size = len(queue)
        current_level = []

        # Process all devices of the current level
        for _ in range(level_size):

            current_id = queue.dequeue()
            current_level.append(current_id)

            current = graph.get_vertex(current_id)

            # Check router forwarding rule
            if current.device_type == "Router" and not forward_routers:
                continue

            deferred = []

            # Explore neighboring devices
            for neighbor_id, link in graph.neighbors(current_id):
                if counter is not None:
                    counter["count"] += 1

                if visited.contains(neighbor_id):
                    continue

                if link is None or link.blocked:
                    continue

                neighbor = graph.get_vertex(neighbor_id)

                if neighbor is None or neighbor.state == "isolated":
                    continue

                # Check firewall rule
                if block_firewalls and neighbor.device_type == "Firewall":
                    continue

                visited.put(neighbor_id, True)

                # Give priority to servers
                if servers_first and neighbor.device_type != "Server":
                    deferred.append(neighbor_id)
                else:
                    queue.enqueue(neighbor_id)

            # Enqueue remaining devices
            for neighbor_id in deferred:
                queue.enqueue(neighbor_id)

        levels.append(current_level)

    return levels

# DFS traversal
def dfs_order(graph, start_device_id, rules=None, counter=None):

    if rules is None:
        rules = ["Routers pass infection on"]

    block_firewalls = "Firewalls block infection" in rules
    forward_routers = "Routers pass infection on" in rules
    servers_first = "Servers are more vulnerable" in rules

    # Validate starting device
    start = graph.get_vertex(start_device_id)

    if start is None:
        raise ValueError("Starting device does not exist.")

    if start.state == "isolated":
        raise ValueError("Starting device is isolated.")

    if block_firewalls and start.device_type == "Firewall":
        raise ValueError("A protected firewall cannot be the starting device.")

    # Initialize DFS
    stack = Stack()
    visited = HashTable()
    order = []

    stack.push(start_device_id)

    while not stack.is_empty():

        current_id = stack.pop()

        if visited.contains(current_id):
            continue

        visited.put(current_id, True)
        order.append(current_id)

        current = graph.get_vertex(current_id)

        # Check router forwarding rule
        if current.device_type == "Router" and not forward_routers:
            continue

        server_neighbors = []
        other_neighbors = []

        # Explore neighboring devices
        for neighbor_id, link in graph.neighbors(current_id):
            if counter is not None:
                counter["count"] += 1

            if visited.contains(neighbor_id):
                continue

            if link is None or link.blocked:
                continue

            neighbor = graph.get_vertex(neighbor_id)

            if neighbor is None or neighbor.state == "isolated":
                continue

            # Check firewall rule
            if block_firewalls and neighbor.device_type == "Firewall":
                continue

            # Give priority to servers
            if servers_first and neighbor.device_type == "Server":
                server_neighbors.append(neighbor_id)
            else:
                other_neighbors.append(neighbor_id)

        # Push in reverse order because Stack follows LIFO
        for neighbor_id in reversed(server_neighbors + other_neighbors):
            stack.push(neighbor_id)

    return order

def components(graph):

    visited = HashTable()
    groups = []

    # Traverse all devices
    for device in graph.iter_vertices():

        start_id = device.device_id

        if device.state == "isolated" or visited.contains(start_id):
            continue

        # Start BFS for a new component
        queue = Queue()
        group = []

        visited.put(start_id, True)
        queue.enqueue(start_id)

        while not queue.is_empty():

            current_id = queue.dequeue()
            group.append(current_id)

            # Explore neighboring devices
            for neighbor_id, link in graph.neighbors(current_id):

                if link is None or link.blocked or visited.contains(neighbor_id):
                    continue

                neighbor = graph.get_vertex(neighbor_id)

                if neighbor is None or neighbor.state == "isolated":
                    continue

                visited.put(neighbor_id, True)
                queue.enqueue(neighbor_id)

        # Store the completed component
        groups.append(group)

    return groups
