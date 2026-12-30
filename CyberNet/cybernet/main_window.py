import customtkinter as ctk

from cybernet import theme
from cybernet.backend.service import BackendService
from cybernet.components.header import Header
from cybernet.components.sidebar import Sidebar
from cybernet.screens.algorithm_lab_screen import AlgorithmLabScreen
from cybernet.screens.dashboard_screen import DashboardScreen
from cybernet.screens.defence_analysis_screen import DefenceAnalysisScreen
from cybernet.screens.network_builder_screen import NetworkBuilderScreen
from cybernet.screens.packet_routing_screen import PacketRoutingScreen
from cybernet.screens.security_alerts_screen import SecurityAlertsScreen
from cybernet.screens.threat_simulation_screen import ThreatSimulationScreen

# key -> screen class. To add a new screen: create the file, add it here
# and add one line in components/sidebar.py (NAV_ITEMS).
SCREENS = {
    "dashboard": DashboardScreen,
    "builder": NetworkBuilderScreen,
    "threat": ThreatSimulationScreen,
    "defence": DefenceAnalysisScreen,
    "routing": PacketRoutingScreen,
    "alerts": SecurityAlertsScreen,
    "lab": AlgorithmLabScreen,
}


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=theme.BG)
        self.title("CyberNet - Network Security Analysis and Defence System")
        w, h = theme.DEFAULT_WINDOW
        w = min(w, self.winfo_screenwidth() - 30)
        h = min(h, self.winfo_screenheight() - 80)
        self.geometry(f"{w}x{h}")
        self.minsize(*theme.MIN_WINDOW)

        self.backend = BackendService()

        # layout: sidebar | (header over content)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self.show_screen)
        self.sidebar.grid(row=0, column=0, sticky="nsw")

        main = ctk.CTkFrame(self, fg_color=theme.BG, corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        self.header = Header(main)
        self.header.grid(row=0, column=0, sticky="ew")

        content = ctk.CTkFrame(main, fg_color=theme.BG, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self.screens = {}
        for key, screen_class in SCREENS.items():
            screen = screen_class(content, self.backend)
            screen.grid(row=0, column=0, sticky="nsew")
            self.screens[key] = screen

        self.current_screen = None
        self.show_screen("dashboard")

    def show_screen(self, key):
        screen = self.screens[key]
        if self.current_screen is not None:
            self.current_screen.on_hide()
        self.current_screen = screen
        screen.tkraise()
        self.sidebar.set_active(key)
        self.header.set_screen(screen.TITLE, screen.SUBTITLE, list(SCREENS).index(key) + 1)
        screen.on_show()
