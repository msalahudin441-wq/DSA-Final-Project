"""
base_screen.py
--------------
Every screen inherits from BaseScreen. It gives each screen:

    self.backend     the shared BackendService
    self.TITLE       shown in the header
    self.SUBTITLE    shown under the title
    on_show()        called each time the user opens the screen (refresh your data here)
    make_side_panel  helper that builds the scrollable control column
"""

import customtkinter as ctk

from cybernet import theme


class BaseScreen(ctk.CTkFrame):
    TITLE = "Screen"
    SUBTITLE = ""

    def __init__(self, parent, backend):
        super().__init__(parent, fg_color=theme.BG, corner_radius=0)
        self.backend = backend
        self.build()

    def build(self):
        """Create the widgets. Override in each screen."""
        raise NotImplementedError

    def on_show(self):
        """Called every time this screen becomes visible. Override if needed."""

    # ---- layout helpers ----
    def make_side_panel(self, width=330):
        """A scrollable column of controls for the right-hand side."""
        panel = ctk.CTkScrollableFrame(self, width=width, fg_color="transparent",
                                       corner_radius=0)
        panel.grid_columnconfigure(0, weight=1)
        return panel

    @staticmethod
    def two_columns(parent):
        """Make a frame with two equal columns for side-by-side inputs."""
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid_columnconfigure((0, 1), weight=1, uniform="cols")
        return f
