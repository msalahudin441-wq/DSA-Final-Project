import sys

BG = "#F5F1E6"
BG_SIDEBAR = "#0D3338"
BG_CARD = "#FFFDF8"
BG_CARD_ALT = "#F1F2EC"
BG_CANVAS = "#FBF9F1"
BORDER = "#CFD3CC"
TEXT = "#152B30"
TEXT_MUTED = "#53656B"
TEXT_DIM = "#627278"
ACCENT = "#204FC9"
ACCENT_HOVER = "#153C9E"
ACCENT_DARK = "#19575A"
LIME = "#DBF5A2"
SIDE_TEXT = "#DAE8E4"
SIDE_MUTED = "#A6C3BD"
WASH = "#E4EDE5"

SUCCESS = "#087957"
WARNING = "#B64F18"
DANGER = "#AD392C"
ISOLATED = "#63717B"
MST = "#57288C"
BLOCKED = "#C4312F"
LINE = "#657679"
SEVERITY_COLORS = {"Critical": DANGER, "High": WARNING, "Medium": "#916010", "Low": SUCCESS}
STATE_COLORS = {"healthy": SUCCESS, "infected": DANGER, "suspicious": WARNING, "isolated": ISOLATED}
DEVICE_TYPES = ["Computer", "Server", "Router", "Firewall"]

if sys.platform == "darwin":
    FONT_FAMILY = "Helvetica Neue"
    MONO_FAMILY = "Menlo"
    SERIF = "Georgia"
elif sys.platform == "win32":
    FONT_FAMILY = "Segoe UI"
    MONO_FAMILY = "Consolas"
    SERIF = "Georgia"
else:
    FONT_FAMILY = "DejaVu Sans"
    MONO_FAMILY = "DejaVu Sans Mono"
    SERIF = "Liberation Serif"

FONT_TITLE = (SERIF, 44, "bold")
FONT_HEADING = (SERIF, 23, "bold")
FONT_SUBHEADING = (SERIF, 21, "bold")
FONT_BODY = (FONT_FAMILY, 13)
FONT_SMALL = (FONT_FAMILY, 12)
FONT_BIG_NUMBER = (SERIF, 38, "bold")
FONT_MONO = (MONO_FAMILY, 12)
LABEL = (MONO_FAMILY, 11, "bold")

SIDEBAR_WIDTH = 218
HEADER_HEIGHT = 100
RADIUS = 2
PAD = 21
MIN_WINDOW = (1100, 700)
DEFAULT_WINDOW = (1360, 820)
