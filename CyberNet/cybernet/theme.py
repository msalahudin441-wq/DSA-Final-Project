"""
theme.py
--------
Every colour, font and size used by CyberNet lives here.
Change a value once and the whole application updates.
"""

# ---------- Colours ----------
BG = "#0b1020"            # window background
BG_SIDEBAR = "#0d1326"    # sidebar background
BG_CARD = "#131a30"       # cards / panels
BG_CARD_ALT = "#18213d"   # inputs, table headers, hover
BG_CANVAS = "#0a0f1e"     # graph canvas background
BORDER = "#222c4a"

TEXT = "#e6ebf7"
TEXT_MUTED = "#8a96b8"
TEXT_DIM = "#5b6788"

ACCENT = "#00d4ff"        # cyan: main accent
ACCENT_HOVER = "#33ddff"
ACCENT_DARK = "#073b4c"
SUCCESS = "#2ee6a6"       # healthy devices / success
WARNING = "#ffb020"       # suspicious / medium
DANGER = "#ff4d6d"        # infected / critical
ISOLATED = "#7c8aa8"      # isolated devices
PURPLE = "#a78bfa"

SEVERITY_COLORS = {
    "Critical": DANGER,
    "High": "#ff8a4c",
    "Medium": WARNING,
    "Low": SUCCESS,
}

# Device state -> colour used by the network canvas
STATE_COLORS = {
    "healthy": SUCCESS,
    "infected": DANGER,
    "isolated": ISOLATED,
    "suspicious": WARNING,
}

# Device type -> short label drawn inside the node
DEVICE_TYPES = ["Computer", "Server", "Router", "Firewall"]
DEVICE_SYMBOLS = {
    "Computer": "PC",
    "Server": "SV",
    "Router": "RT",
    "Firewall": "FW",
}

# ---------- Fonts ----------
FONT_FAMILY = "Segoe UI"          # falls back automatically on Linux/macOS
MONO_FAMILY = "Consolas"

FONT_TITLE = (FONT_FAMILY, 24, "bold")
FONT_HEADING = (FONT_FAMILY, 16, "bold")
FONT_SUBHEADING = (FONT_FAMILY, 13, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_SMALL = (FONT_FAMILY, 11)
FONT_BIG_NUMBER = (FONT_FAMILY, 30, "bold")
FONT_MONO = (MONO_FAMILY, 11)

# ---------- Sizes ----------
SIDEBAR_WIDTH = 230
HEADER_HEIGHT = 64
RADIUS = 12
PAD = 16
MIN_WINDOW = (1100, 700)
DEFAULT_WINDOW = (1360, 820)
