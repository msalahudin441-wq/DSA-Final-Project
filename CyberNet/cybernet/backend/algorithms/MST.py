from ..Structures.minHeap import MinHeap
from ..Structures.HashTable import HashTable
# Prim's Algorithm
def prim_mst(graph, counter=None):

    # Empty graph or single vertex
    if len(graph) <= 1:
        return [], 0

    visited = HashTable()
    heap = MinHeap()

    selected_links = []
    total_cost = 0

    # Mark a device as visited and add its connections
    def visit(device_id):

        visited.put(device_id, True)

        for neighbor_id, link in graph.neighbors(device_id):
            if counter is not None:
                counter["count"] += 1

            if not visited.contains(neighbor_id):

                heap.push((link.cost, device_id, neighbor_id))

    # Start from any available device
    start = next(graph.iter_vertices())

    visit(start.device_id)

    # Continue until all devices are visited
    while len(visited) < len(graph):

        # Check for disconnected network
        if heap.is_empty():
            raise ValueError("The network is disconnected.")

        # Extract the minimum cost connection
        cost, source, target = heap.pop()

        # Skip already visited devices
        if visited.contains(target):
            continue

        # Select the connection
        selected_links.append(graph.get_edge(source, target))

        total_cost += cost

        # Visit the newly connected device
        visit(target)

    return selected_links, total_cost

# Kruskal's Algorithm
def kruskal_mst(graph, counter=None):

    from ..Structures.DisjointSet import DisjointSet

    if len(graph) <= 1:
        return [], 0

    groups = DisjointSet()
    heap = MinHeap()

    selected_links = []
    total_cost = 0

    # Create separate sets for all devices
    for device in graph.iter_vertices():
        groups.make_set(device.device_id)

    # Insert all edges into MinHeap
    for link in graph.iter_edges():
        heap.push((link.cost, link.source, link.target))

    # Continue until V-1 edges are selected
    while len(selected_links) < len(graph) - 1:

        if heap.is_empty():
            raise ValueError("Network is disconnected.")

        cost, source, target = heap.pop()
        if counter is not None:
            counter["count"] += 1

        # Accept edge only if it doesn't create a cycle
        if groups.union(source, target):

            selected_links.append(
                graph.get_edge(source, target)
            )

            total_cost += cost

    return selected_links, total_cost
