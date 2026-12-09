"""
sample_data.py
--------------
Hard-coded sample data so the UI looks alive before the backend exists.
Once the backend is ready, the screens will ask BackendService instead.
"""

from cybernet.backend.models import Device, Link, Alert


def get_sample_devices():
    return [
        Device(1, "Router-Core", "Router", "192.168.1.1", 0.50, 0.50),
        Device(2, "Firewall-A", "Firewall", "192.168.1.2", 0.50, 0.18),
        Device(3, "Web-Server", "Server", "192.168.1.10", 0.82, 0.22),
        Device(4, "DB-Server", "Server", "192.168.1.11", 0.90, 0.55),
        Device(5, "Router-East", "Router", "192.168.2.1", 0.75, 0.80),
        Device(6, "PC-Lab-1", "Computer", "192.168.2.21", 0.55, 0.90),
        Device(7, "PC-Lab-2", "Computer", "192.168.2.22", 0.90, 0.88),
        Device(8, "Router-West", "Router", "192.168.3.1", 0.25, 0.78),
        Device(9, "PC-Admin", "Computer", "192.168.3.31", 0.08, 0.60),
        Device(10, "PC-Staff-1", "Computer", "192.168.3.32", 0.12, 0.90),
        Device(11, "File-Server", "Server", "192.168.3.40", 0.38, 0.92),
        Device(12, "Firewall-B", "Firewall", "192.168.4.2", 0.22, 0.30),
        Device(13, "PC-Guest", "Computer", "192.168.4.50", 0.06, 0.28),
        Device(14, "Mail-Server", "Server", "192.168.4.60", 0.30, 0.08),
    ]


def get_sample_links():
    return [
        Link(1, 2, 5, 2), Link(1, 5, 12, 4), Link(1, 8, 10, 3),
        Link(2, 3, 8, 3), Link(2, 14, 6, 2), Link(2, 12, 9, 3),
        Link(3, 4, 7, 2), Link(4, 5, 11, 4), Link(5, 6, 4, 1),
        Link(5, 7, 5, 1), Link(8, 9, 6, 2), Link(8, 10, 5, 2),
        Link(8, 11, 7, 2), Link(12, 13, 4, 1), Link(12, 9, 8, 3),
        Link(1, 12, 14, 5), Link(6, 11, 15, 4),
    ]


def get_sample_alerts():
    return [
        Alert(1, "Critical", 1, "PC-Guest", "Ransomware signature detected", "10:42:11"),
        Alert(2, "High", 2, "Web-Server", "Multiple failed login attempts", "10:42:48"),
        Alert(3, "Medium", 3, "Router-East", "Unusual traffic spike", "10:43:20"),
        Alert(4, "Low", 4, "PC-Lab-1", "Outdated antivirus definitions", "10:44:02"),
        Alert(5, "Critical", 1, "DB-Server", "Unauthorized data export", "10:44:35"),
        Alert(6, "High", 2, "Firewall-B", "Port scan from external host", "10:45:10"),
        Alert(7, "Medium", 3, "Mail-Server", "Suspicious attachment blocked", "10:45:59"),
        Alert(8, "Low", 4, "PC-Staff-1", "USB device connected", "10:46:30"),
    ]


def get_sample_recent_activity():
    return [
        ("10:46:30", "Low alert from PC-Staff-1: USB device connected"),
        ("10:45:59", "Mail-Server blocked a suspicious attachment"),
        ("10:45:10", "Port scan detected on Firewall-B"),
        ("10:44:35", "Critical alert from DB-Server"),
        ("10:42:11", "PC-Guest flagged as infected"),
        ("10:40:00", "Network loaded with 14 devices"),
    ]


def get_sample_dashboard_stats():
    return {
        "devices": 14,
        "links": 17,
        "infected": 1,
        "isolated": 0,
        "alerts": 8,
        "avg_delay": "7.9 ms",
    }


def get_sample_bst_values():
    return [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]


def get_sample_benchmarks():
    """Sample numbers only. Real numbers will come from the backend."""
    return {
        "Sorting": [("Bubble Sort", 412.0, 49995000), ("Merge Sort", 18.5, 133000),
                    ("Quick Sort", 14.2, 150000), ("Heap Sort", 22.8, 160000)],
        "Searching": [("Linear Search", 3.4, 5000), ("Binary Search", 0.02, 13),
                      ("BST Search", 0.04, 20), ("Red-Black Search", 0.03, 14)],
        "Network": [("BFS", 1.2, 380), ("DFS", 1.1, 380),
                    ("Dijkstra", 2.9, 640), ("Prim MST", 3.1, 700), ("Kruskal MST", 2.7, 620)],
    }
