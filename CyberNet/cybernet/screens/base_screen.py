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

    def on_hide(self):
        return

    def make_side_panel(self, width=318, parent=None):
        """A scrollable column of controls for the right-hand side."""
        if parent is None:
            parent = self
        panel = ctk.CTkScrollableFrame(parent, width=width, fg_color="transparent",
                                       scrollbar_button_color="#AFBBB2", scrollbar_button_hover_color=theme.TEXT_MUTED, corner_radius=0)
        panel.grid_columnconfigure(0, weight=1)
        return panel

    @staticmethod
    def two_columns(parent):
        """Make a frame with two equal columns for side-by-side inputs."""
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid_columnconfigure((0, 1), weight=1, uniform="cols")
        return f
