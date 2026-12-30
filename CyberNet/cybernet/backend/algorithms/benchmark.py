from ipaddress import IPv4Address
from time import perf_counter_ns
from random import Random

from ..models import BenchmarkResult, Link, Device
from ..Structures.graph import Graph
from ..Structures.bst import BST
from ..Structures.red_black_tree import RedBlackTree
from .dijkstra import dijkstra
from .MST import prim_mst, kruskal_mst
from .sorting import sort_items
from .searching import linear_search, binary_search
from .traversal import bfs_levels, dfs_order


def run(category, size):
    if type(size) is not int or size <= 0:
        raise ValueError("Dataset size must be a positive integer.")

    rng = Random(42)
    if category == "Sorting":
        return _benchmark_sorting(size, rng)
    if category == "Searching":
        return _benchmark_searching(size, rng)
    if category == "Network":
        return _benchmark_network(size, rng)
    raise ValueError("Choose Sorting, Searching or Network.")


def _benchmark_sorting(size, rng):
    values = []
    for i in range(size):
        values.append(rng.randrange(size))

    expected = sorted(values)
    algorithms = ["Merge Sort", "Quick Sort", "Heap Sort"]
    if size <= 5000:
        algorithms.append("Insertion Sort")
        algorithms.append("Bubble Sort")

    results = []
    for name in algorithms:
        data = values.copy()
        start = perf_counter_ns()
        ordered, comparisons = sort_items(data, name)
        end = perf_counter_ns()

        if ordered != expected:
            raise ValueError(f"Incorrect result for {name}.")

        time_ms = (end - start) / 1000000
        results.append(BenchmarkResult(name, time_ms, comparisons))

    return results


def _benchmark_searching(size, rng):
    values = []
    for i in range(size):
        values.append(i * 2)

    keys = values.copy()
    rng.shuffle(keys)
    bst = BST()
    rb = RedBlackTree()
    for key in keys:
        bst.insert(key)
        rb.insert(key)

    targets = []
    expected = []
    for i in range(20):
        targets.append(rng.randrange(size) * 2)
        expected.append(True)
        targets.append(rng.randrange(size) * 2 + 1)
        expected.append(False)

    results = []
    for name in ["Linear Search", "Binary Search", "BST", "Red-Black Tree"]:
        comparisons = 0
        answers = []
        start = perf_counter_ns()

        for target in targets:
            if name == "Linear Search":
                found, count = linear_search(values, target)
            elif name == "Binary Search":
                found, count = binary_search(values, target)
            elif name == "BST":
                found, count = bst.search(target)
            else:
                found, count = rb.search(target)
            comparisons += count
            answers.append(found)

        end = perf_counter_ns()
        if answers != expected:
            raise ValueError(f"Incorrect result for {name}.")

        time_ms = (end - start) / 1000000
        results.append(BenchmarkResult(name, time_ms, comparisons))

    return results


def _benchmark_network(size, rng):
    graph = Graph()
    for i in range(1, size + 1):
        ip = str(IPv4Address(i))
        device = Device(i, f"Node {i}", "Computer", ip, 0.5, 0.5)
        graph.add_vertex(device)

        if i > 1:
            delay = rng.randint(1, 20)
            cost = rng.randint(1, 20)
            graph.add_edge(Link(i - 1, i, delay, cost))

        if i > 2:
            source = rng.randint(1, i - 2)
            delay = rng.randint(1, 20)
            cost = rng.randint(1, 20)
            graph.add_edge(Link(source, i, delay, cost))

    results = []

    counter = {"count": 0}
    start = perf_counter_ns()
    levels = bfs_levels(graph, 1, counter=counter)
    end = perf_counter_ns()
    time_ms = (end - start) / 1000000
    results.append(BenchmarkResult("BFS", time_ms, counter["count"]))

    counter = {"count": 0}
    start = perf_counter_ns()
    order = dfs_order(graph, 1, counter=counter)
    end = perf_counter_ns()
    time_ms = (end - start) / 1000000
    results.append(BenchmarkResult("DFS", time_ms, counter["count"]))

    visited = []
    for level in levels:
        for device_id in level:
            visited.append(device_id)

    expected = list(range(1, size + 1))
    if sorted(visited) != expected or sorted(order) != expected:
        raise ValueError("Incorrect traversal result.")

    counter = {"count": 0}
    start = perf_counter_ns()
    path, delay = dijkstra(graph, 1, size, counter)
    end = perf_counter_ns()
    time_ms = (end - start) / 1000000
    results.append(BenchmarkResult("Dijkstra", time_ms, counter["count"]))

    if len(path) == 0 or path[0] != 1 or path[-1] != size:
        raise ValueError("Incorrect route.")

    total_delay = 0
    for i in range(len(path) - 1):
        link = graph.get_edge(path[i], path[i + 1])
        total_delay += link.delay
    if total_delay != delay:
        raise ValueError("Incorrect route delay.")

    counter = {"count": 0}
    start = perf_counter_ns()
    prim_links, prim_cost = prim_mst(graph, counter=counter)
    end = perf_counter_ns()
    time_ms = (end - start) / 1000000
    results.append(BenchmarkResult("Prim", time_ms, counter["count"]))

    counter = {"count": 0}
    start = perf_counter_ns()
    links, cost = kruskal_mst(graph, counter=counter)
    end = perf_counter_ns()
    time_ms = (end - start) / 1000000

    if len(links) != size - 1 or len(prim_links) != size - 1 or cost != prim_cost:
        raise ValueError("Incorrect minimum spanning tree.")

    results.append(BenchmarkResult("Kruskal", time_ms, counter["count"]))
    return results
