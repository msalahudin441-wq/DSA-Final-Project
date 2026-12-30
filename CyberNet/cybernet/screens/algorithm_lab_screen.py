import customtkinter as ctk

from cybernet import theme
from cybernet.components.bar_chart import BarChart
from cybernet.components.buttons import ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo, LabeledEntry
from cybernet.components.log_panel import LogPanel
from cybernet.components.tables import DataTable
from cybernet.components.tree_canvas import TreeCanvas
from threading import Thread
from tkinter import ttk
from cybernet.screens.base_screen import BaseScreen


class AlgorithmLabScreen(BaseScreen):
    TITLE = "Algorithm Laboratory"
    SUBTITLE = "Compare algorithms on the same data and explore tree structures"

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tabs = ctk.CTkTabview(self, fg_color=theme.BG, corner_radius=theme.RADIUS,
                                   segmented_button_fg_color=theme.BG_CARD,
                                   segmented_button_selected_color=theme.ACCENT_DARK,
                                   segmented_button_selected_hover_color=theme.ACCENT_DARK,
                                   segmented_button_unselected_color=theme.BG_CARD,
                                   segmented_button_unselected_hover_color=theme.BG_CARD_ALT,
                                   text_color=theme.TEXT)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=theme.PAD, pady=(0, theme.PAD))
        self._build_benchmark_tab(self.tabs.add("Benchmark"))
        self._build_tree_tab(self.tabs.add("Trees"))

    # Benchmark tab
    def _build_benchmark_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        results = Card(tab, "Results")
        results.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        results.body.grid_rowconfigure(1, weight=1)
        results.body.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(results.body, text="Execution time (ms)", font=theme.FONT_SMALL,
                     text_color=theme.TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="ew")
        self.chart = BarChart(results.body)
        self.chart.grid(row=1, column=0, sticky="nsew", pady=(2, 10))
        self.bench_table = DataTable(results.body, [("algo", "Algorithm", 160),
                                                    ("time", "Time (ms)", 100),
                                                    ("ops", "Operations", 120)], height=6)
        self.bench_table.grid(row=2, column=0, sticky="nsew")

        side = self.make_side_panel(300, tab)
        side.grid(row=0, column=1, sticky="ns")
        setup = Card(side, "Benchmark Setup")
        setup.pack(fill="x", pady=(0, 10))
        self.category_in = LabeledCombo(setup.body, "Category", ["Sorting", "Searching", "Network"])
        self.category_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.size_in = LabeledCombo(setup.body, "Dataset size",
                                    ["100", "1000", "5000", "10000", "50000"])
        self.size_in.set("1000")
        self.size_in.grid(row=1, column=0, sticky="ew", pady=3)
        self.run_button = primary_button(setup.body, "Run Benchmark", self.on_run_benchmark)
        self.run_button.grid(row=2, column=0, sticky="ew", pady=(8, 3))
        self.running = False
        ghost_button(setup.body, "Clear Results", self.on_clear_benchmark
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        logs = Card(side, "Lab Log")
        logs.pack(fill="x")
        self.bench_log = LogPanel(logs.body, height=160)
        self.bench_log.grid(row=0, column=0, sticky="ew")

    def on_run_benchmark(self):
        if self.running:
            return
        self.on_clear_benchmark()
        self.category = self.category_in.get()
        self.size = int(self.size_in.get())
        self.running = True
        self.run_button.configure(state="disabled", text="Running...")
        self.bench_log.write(f"Running {self.category} on {self.size:,} items.")
        self.results = []
        self.error = None
        self.worker = Thread(target=self.measure, daemon=True)
        self.worker.start()
        self.after(60, self.show_results)

    def measure(self):
        try:
            self.results = self.backend.run_benchmark(self.category, self.size)
        except Exception as error:
            self.error = str(error)

    def show_results(self):
        if self.worker.is_alive():
            self.after(60, self.show_results)
            return
        self.running = False
        self.run_button.configure(state="normal", text="Run Benchmark")
        if self.error is not None:
            self.bench_log.write(self.error, "danger")
            return

        bars = []
        rows = []
        for result in self.results:
            bars.append((result.algorithm, result.time_ms))
            rows.append((result.algorithm, f"{result.time_ms:.4f}", f"{result.operations:,}"))
        self.chart.set_data(bars, "ms")
        self.bench_table.set_rows(rows)
        self.bench_log.write(f"{self.category} finished on {self.size:,} items.", "success")
        if self.category == "Searching":
            self.bench_log.write("40 lookups per algorithm. Operations count key checks.")
        elif self.category == "Sorting":
            self.bench_log.write("Operations count key comparisons.")
            if self.size > 5000:
                self.bench_log.write("Skipped Bubble and Insertion Sort above 5,000 items.", "warning")
        else:
            self.bench_log.write("Operations count neighbors examined, or edges popped for Kruskal.")

    def on_clear_benchmark(self):
        if self.running:
            self.bench_log.write("Wait for the current run to finish.", "warning")
            return
        self.chart.set_data([])
        self.bench_table.set_rows([])
        self.bench_log.clear()

    def _build_tree_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        canvas_card = Card(tab, "Tree View")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.tree_canvas = TreeCanvas(canvas_card.body)
        self.tree_canvas.grid(row=0, column=0, sticky="nsew")
        x_bar = ttk.Scrollbar(canvas_card.body, orient="horizontal", command=self.tree_canvas.xview)
        y_bar = ttk.Scrollbar(canvas_card.body, orient="vertical", command=self.tree_canvas.yview)
        self.tree_canvas.configure(xscrollcommand=x_bar.set, yscrollcommand=y_bar.set)
        x_bar.grid(row=1, column=0, sticky="ew")
        y_bar.grid(row=0, column=1, sticky="ns")
        self.traversal_label = ctk.CTkTextbox(canvas_card.body, height=62, wrap="word", fg_color=theme.BG_CANVAS,
                                              font=theme.FONT_MONO, text_color=theme.ACCENT)
        self.traversal_label.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.show_order("Build a tree to see its traversal.")

        side = self.make_side_panel(300, tab)
        side.grid(row=0, column=1, sticky="ns")

        build = Card(side, "Build Tree")
        build.pack(fill="x", pady=(0, 10))
        self.tree_type = LabeledCombo(build.body, "Tree type", ["Binary Search Tree", "Red-Black Tree"],
                                      self.change_tree)
        self.tree_type.grid(row=0, column=0, sticky="ew", pady=3)
        self.values_in = LabeledEntry(build.body, "Values (comma separated)")
        self.values_in.grid(row=1, column=0, sticky="ew", pady=3)
        primary_button(build.body, "Build Tree", self.on_build_tree
                       ).grid(row=2, column=0, sticky="ew", pady=(8, 3))

        ghost_button(build.body, "Use Current Device IDs", self.device_ids
                     ).grid(row=3, column=0, sticky="ew", pady=3)
        self.key_in = LabeledEntry(build.body, "Search for a key")
        self.key_in.grid(row=4, column=0, sticky="ew", pady=3)
        ghost_button(build.body, "Search Tree", self.search_tree
                     ).grid(row=5, column=0, sticky="ew", pady=3)

        trav = Card(side, "Traversals")
        trav.pack(fill="x", pady=(0, 10))
        for i, order in enumerate(["Inorder", "Preorder", "Postorder"]):
            ghost_button(trav.body, order, lambda o=order: self.on_traverse(o)
                         ).grid(row=i, column=0, sticky="ew", pady=3)

        logs = Card(side, "Tree Log")
        logs.pack(fill="x")
        self.tree_log = LogPanel(logs.body, height=140)
        self.tree_log.grid(row=0, column=0, sticky="ew")

    def change_tree(self, name):
        if self.tree_canvas.root_node is not None:
            self.on_build_tree()

    def show_order(self, text):
        self.traversal_label.configure(state="normal")
        self.traversal_label.delete("1.0", "end")
        self.traversal_label.insert("1.0", text)
        self.traversal_label.configure(state="disabled")

    def device_ids(self):
        ids = []
        for device in self.backend.devices:
            ids.append(str(device.device_id))
        if not ids:
            self.tree_log.write("Add a device in Network Builder first.", "warning")
            return
        self.values_in.set(", ".join(ids))
        self.on_build_tree()

    def on_build_tree(self):
        values = []
        try:
            for value in self.values_in.get().split(","):
                values.append(int(value.strip()))
        except ValueError:
            self.tree_log.write("Enter integers separated by commas.", "warning")
            return

        name = self.tree_type.get()
        if name == "Red-Black Tree":
            root = self.backend.build_red_black_tree(values)
        else:
            root = self.backend.build_bst(values)
        self.tree_canvas.set_tree(root)
        count = len(self.backend.traverse_tree("inorder"))
        self.show_order(f"{name} with {count} unique keys")
        self.tree_log.write(f"Built {name} with {count} unique keys.", "success")

    def search_tree(self):
        if self.tree_canvas.root_node is None:
            self.tree_log.write("Build a tree first.", "warning")
            return
        try:
            key = int(self.key_in.get())
        except ValueError:
            self.tree_log.write("Enter one integer to search.", "warning")
            return
        found, comparisons = self.backend.search_tree(key)
        if found:
            self.tree_canvas.highlight([key])
            self.tree_log.write(f"Found {key} in {comparisons} checks.", "success")
        else:
            self.tree_canvas.highlight([])
            self.tree_log.write(f"Missing {key} after {comparisons} checks.", "warning")

    def on_traverse(self, order):
        values = self.backend.traverse_tree(order.lower())
        if not values:
            self.tree_log.write("Build a tree first.", "warning")
            return
        self.tree_canvas.highlight(values)
        self.show_order(order + "  |  " + " → ".join(map(str, values)))
        self.tree_log.write(f"{order} traversal complete.", "accent")
