# CyberNet

**Network Security Analysis and Defence System**  
DSA final project · Awais and Salahudin · UET Lahore

CyberNet runs a virtual network on your computer. It starts empty and keeps the current session in memory. Closing the window clears the network, alerts and event history. The app uses no real traffic or external devices.

## Run the app

Extract the ZIP first. Open a terminal in the CyberNet folder containing main.py. Use Python 3.10 or newer with Tkinter, preferably Python 3.12. If the command python3 -m tkinter opens a window, Tkinter is ready.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 main.py
```

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The app needs a graphical desktop. On Linux, install your distribution's Tk package if the Tkinter import fails. On macOS use a Python installation that includes Tk. The application imports files by their exact case, including Structures, HashTable.py and MST.py. Run main.py from the extracted folder.

## Place devices

Open Network Builder. Drag a Computer, Server, Router or Firewall from the icon tray onto an empty spot on the map. You can also click an icon and then click the map. Press Esc to cancel placement.

Type a name or virtual IP before placing an icon to use your own values. CyberNet fills in blank fields when you place an icon. For example, the first computer on an empty map gets Computer-1 and 10.0.0.1. The Add Device button still accepts a complete form.

Drag an existing device to move it. Its links follow as you drag. Undo last edit reverses one placement, move, deletion or connection change at a time.

The dot on each icon shows device health. Emerald means healthy, brick red means infected, burnt orange means suspicious and slate grey means isolated. Cobalt marks the shortest path, deep violet marks the minimum spanning tree and dashed red marks blocked links.

## Four-device demonstration

In Network Builder, add four Computers named A, B, C and D in that order. Give them IPs 10.0.0.1 through 10.0.0.4. Add these undirected connections.

| From | To | Delay in ms | Cost |
| --- | --- | ---: | ---: |
| A | B | 2 | 5 |
| A | C | 6 | 1 |
| B | C | 1 | 2 |
| B | D | 7 | 1 |
| C | D | 2 | 6 |

1. **Network Builder.** Scroll down the right panel for Map tools. Find 10.0.0.2, delete B, then undo. All five links should return. Drag a device and undo again to restore its position. Click a link to select its endpoints before removing it. Prim and Kruskal should both return three links costing 4.
2. **Packet Routing.** Select A and D. The fastest route A → B → C → D takes 5 ms. Click B–C to block it and request an alternative. The best remaining route takes 8 ms. Also block A–C and it takes 9 ms. Block B–D as well and no route remains. Use the connection dropdown if lines overlap. Unblock all, send twice and watch the packets arrive in order. Note a delivery event ID from the Packet Log.
3. **Threat Simulation.** Choose A and start BFS. A is infected first, then B and C, then D. Pause to advance one step at a time. Reset and try DFS. Firewall protection excludes firewalls. Disabling router forwarding stops expansion at routers. Server priority visits eligible servers first among siblings. Leaving this screen stops the timer and preserves the current health states.
4. **Defence Analysis.** Isolate B and C. The remaining network splits into two groups. Restore both for one connected group. Restoring ends isolation and recovers the prior health. Reset Infection on the simulation screen clears simulated infections and preserves isolation.
5. **Security Alerts.** Generate three alerts, sort by severity, then process one. The highest severity wins and the oldest ID breaks a tie. Two pending alerts remain. Show All returns to creation order.
6. **Dashboard.** Check four devices, five links and 3.6 ms average delay. Look up the packet delivery ID in Recent Activity. Scroll tables horizontally for long messages.
7. **Algorithm Laboratory.** Open Trees and enter 30, 20, 10. The BST has root 30. The Red-Black Tree has black root 20 with red children 10 and 30. Inorder returns 10, 20, 30 in both. Repeated keys are ignored. Use Current Device IDs builds from the network. Try searching for a present and an absent key.

## Benchmark measurements

Run each category at size 100 first. The runner creates separate inputs with a fixed seed. Dataset creation and validation are outside the measured times. Timings depend on your machine. Large runs use a background thread.

| Category | What is measured |
| --- | --- |
| Sorting | Key comparisons on identical copies. Above 5,000 items the lab skips Bubble and Insertion Sort and records the skip in the Lab Log. |
| Searching | Key checks for the same 20 hits and 20 misses. Both trees use the same shuffled insertion order. Binary search uses sorted keys. Tree construction is excluded. |
| Network | BFS, DFS, Dijkstra and Prim count neighbor entries examined. Kruskal counts edges popped from the heap. These algorithms solve different tasks. |

## Code guide

| Location inside cybernet | Responsibility |
| --- | --- |
| main_window.py | Navigation and one shared backend instance |
| screens/ | Seven screens and their button callbacks |
| components/ | Canvas drawing, animation, forms, tables and charts |
| backend/models.py | Device, link, undo, alert, packet and benchmark records |
| backend/service.py | Validation, network edits, undo, simulation state, packet queue, alerts, event history and lab actions |
| backend/Structures/ | Linked list, stack, queue, hash table, graph, disjoint sets, min and max heaps, BST and Red-Black Tree |
| backend/algorithms/ | Traversals, Prim, Kruskal, Dijkstra, tree operations, searching, sorting and benchmarking |

The event log keeps records in a linked list and indexes event IDs in a separate Red-Black Tree. Changing the lab tree leaves this index intact. The alert MaxHeap uses negative priority and negative ID because priority 1 is the most urgent. The packet MinHeap orders routes by total delay. The MST algorithms minimize cost. The undo stack applies to builder edits only.
