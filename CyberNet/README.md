# CyberNet - Frontend

Network Security Analysis and Defence System (DSA Final Project).
This package is the **complete UI only**. No algorithms are implemented yet.

## Run

```
pip install -r requirements.txt
python main.py
```

Python 3.9+ with Tkinter (included with the normal Windows/macOS installer).

## Folder structure

```
CyberNet/
├── main.py
├── requirements.txt
└── cybernet/
    ├── main_window.py        window, navigation, screen switching
    ├── theme.py              all colours / fonts / sizes
    ├── backend/
    │   ├── models.py         Device, Link, Alert, PacketResult, BenchmarkResult
    │   └── service.py        BackendService  <-- the ONLY integration point
    ├── data/sample_data.py   sample network, alerts, benchmark numbers
    ├── components/           reusable widgets (no backend knowledge)
    └── screens/              one file per screen
```

## How the UI talks to the backend

Screens never contain algorithm code. They only call methods of
`BackendService` (`cybernet/backend/service.py`) and redraw.
Search the project for `TODO(backend)` to find every placeholder.

| Screen            | BackendService method                         | Your DSA concept            |
|-------------------|-----------------------------------------------|-----------------------------|
| Network Builder   | `add_device`, `remove_device`, `add_link`     | Graph, Linked List          |
|                   | `lookup_by_ip`                                | Hash Table                  |
|                   | `undo_last_change`                            | Stack                       |
|                   | `minimum_spanning_tree(algorithm)`            | Prim / Kruskal              |
| Threat Simulation | `simulate_infection(start_id, rules)`         | BFS + Queue                 |
|                   | `traverse_dfs(start_id)`                      | DFS + Stack                 |
| Defence Analysis  | `isolate_device`, `restore_device`            | Graph                       |
|                   | `check_connectivity()`                        | BFS / DFS components        |
| Packet Routing    | `find_shortest_path(src, dst)`                | Dijkstra + Min Heap         |
|                   | `find_alternative_path(src, dst, blocked)`    | Dijkstra                    |
| Security Alerts   | `generate_alert`, `process_next_alert`        | Max Heap / Priority Queue   |
|                   | `sort_alerts(algorithm)`                      | Sorting algorithms          |
| Algorithm Lab     | `run_benchmark(category, size)`               | Sorting / Searching / Graph |
|                   | `build_bst`, `build_red_black_tree`           | BST, Red-Black Tree         |
|                   | `traverse_tree(order)`                        | Inorder / Pre / Post        |

### Return formats you must follow

- **Infection steps:** list of lists of device ids, e.g. `[[3], [1, 4], [5]]`
  (each inner list = devices infected at that BFS level).
- **Paths:** `PacketResult(path=[1, 5, 7], total_delay=21, found=True, message="...")`
- **Trees:** nested dicts `{"value": 50, "left": {...} | None, "right": {...} | None, "color": "red" | "black" | None}`
- **Benchmarks:** `list[BenchmarkResult(algorithm, time_ms, operations)]`

### Example: replacing a placeholder

```python
# service.py
from my_dsa.graph import Graph
from my_dsa.dijkstra import dijkstra

def find_shortest_path(self, source_id, target_id):
    path, delay = dijkstra(self.graph, source_id, target_id)
    return PacketResult(path=path, total_delay=delay, found=bool(path),
                        message="Shortest path (Dijkstra)")
```

No screen needs to change.

## Network canvas API (`components/network_canvas.py`)

```
canvas.set_graph(devices, links)     canvas.set_path([1, 5, 7])
canvas.set_highlight_links({(1, 2)}) canvas.set_selected(device_id)
canvas.refresh()                     canvas.animate_packet(path, on_done)
canvas.on_node_click / on_node_moved / on_edge_click   (callbacks)
```

Device `state` is one of `healthy`, `infected`, `isolated`, `suspicious`.
After changing states in the backend call `canvas.refresh()`.

## Adding a new screen

1. Create `screens/my_screen.py` with a class inheriting `BaseScreen`.
2. Add it to `SCREENS` in `main_window.py`.
3. Add one line to `NAV_ITEMS` in `components/sidebar.py`.
