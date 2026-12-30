from ..Structures.HashTable import HashTable
from ..Structures.minHeap import MinHeap


def dijkstra(graph, source_id, target_id, counter=None):
    graph.require_vertex(source_id)
    graph.require_vertex(target_id)
    if graph.get_vertex(source_id).state == "isolated" or graph.get_vertex(target_id).state == "isolated":
        return [], 0
    distances = HashTable()
    previous = HashTable()
    heap = MinHeap()
    distances.put(source_id, 0)
    heap.push((0, source_id))

    while not heap.is_empty():
        delay, current = heap.pop()
        if delay != distances.get(current):
            continue

        if current == target_id:
            path = [current]
            while current != source_id:
                current = previous.get(current)
                path.append(current)
            path.reverse()
            return path, delay

        for neighbor, link in graph.neighbors(current):
            if counter is not None:
                counter["count"] += 1
            if link.blocked or graph.get_vertex(neighbor).state == "isolated":
                continue
            candidate = delay + link.delay
            old_delay = distances.get(neighbor)
            if old_delay is None or candidate < old_delay:
                distances.put(neighbor, candidate)
                previous.put(neighbor, current)
                heap.push((candidate, neighbor))

    return [], 0
