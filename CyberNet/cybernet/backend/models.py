"""
models.py
---------
Plain data classes shared by the UI and the (future) backend.
They contain NO algorithm logic. Your teammates can keep using them,
or convert them to your own custom Vertex / Edge classes later.
"""

from dataclasses import dataclass, field


@dataclass
class Device:
    device_id: int
    name: str
    device_type: str          # Computer / Server / Router / Firewall
    ip: str
    x: float                  # position on canvas as a fraction 0..1
    y: float
    state: str = "healthy"    # healthy / infected / isolated / suspicious


@dataclass
class Link:
    source: int               # device_id
    target: int               # device_id
    delay: int = 10           # milliseconds
    cost: int = 1
    blocked: bool = False

@dataclass
class UndoAction:
    kind : str
    payload : dict


@dataclass
class Alert:
    alert_id: int
    severity: str             # Critical / High / Medium / Low
    priority: int             # 1 = highest
    source: str
    message: str
    timestamp: str
    status: str = "Pending"   # Pending / Processed


@dataclass
class PacketResult:
    """What the backend returns after routing a packet."""
    path: list = field(default_factory=list)       # list of device_ids
    total_delay: int = 0
    found: bool = False
    message: str = ""


@dataclass
class BenchmarkResult:
    algorithm: str
    time_ms: float
    operations: int
