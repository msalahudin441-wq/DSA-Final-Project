"""
algorithm_lab_screen.py
-----------------------
Two tabs:
    Benchmark : compare sorting / searching / network algorithms
    Trees     : build and display a BST or Red-Black tree, run traversals

Backend hooks used here:
    run_benchmark(category, dataset_size) -> list[BenchmarkResult]
    build_bst(values), build_red_black_tree(values)  -> nested dict tree
    traverse_tree(order)                              -> list of values
"""

import customtkinter as ctk

from cybernet import theme
from cybernet.components.bar_chart import BarChart
from cybernet.components.buttons import ghost_button, primary_button
from cybernet.components.cards import Card
from cybernet.components.forms import LabeledCombo, LabeledEntry
from cybernet.components.log_panel import LogPanel
from cybernet.components.tables import DataTable
from cybernet.components.tree_canvas import TreeCanvas
from cybernet.data import sample_data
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

    # ------------------------------------------------------------------
    # Benchmark tab
    # ------------------------------------------------------------------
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

        side = self.make_side_panel(300)
        side.grid(row=0, column=1, sticky="ns")
        setup = Card(side, "Benchmark Setup")
        setup.pack(fill="x", pady=(0, 10))
        self.category_in = LabeledCombo(setup.body, "Category", ["Sorting", "Searching", "Network"])
        self.category_in.grid(row=0, column=0, sticky="ew", pady=3)
        self.size_in = LabeledCombo(setup.body, "Dataset size",
                                    ["100", "1000", "5000", "10000", "50000"])
        self.size_in.set("1000")
        self.size_in.grid(row=1, column=0, sticky="ew", pady=3)
        primary_button(setup.body, "Run Benchmark", self.on_run_benchmark
                       ).grid(row=2, column=0, sticky="ew", pady=(8, 3))
        ghost_button(setup.body, "Clear Results", self.on_clear_benchmark
                     ).grid(row=3, column=0, sticky="ew", pady=3)

        logs = Card(side, "Lab Log")
        logs.pack(fill="x")
        self.bench_log = LogPanel(logs.body, height=160)
        self.bench_log.grid(row=0, column=0, sticky="ew")

    def on_run_benchmark(self):
        category, size = self.category_in.get(), int(self.size_in.get())
        results = self.backend.run_benchmark(category, size)
        self.chart.set_data([(r.algorithm, r.time_ms) for r in results], "ms")
        self.bench_table.set_rows([(r.algorithm, f"{r.time_ms:g}", f"{r.operations:,}")
                                   for r in results])
        self.bench_log.write(f"{category} benchmark on {size:,} items finished.", "success")

    def on_clear_benchmark(self):
        self.chart.set_data([])
        self.bench_table.set_rows([])
        self.bench_log.clear()

    # ------------------------------------------------------------------
    # Tree tab
    # ------------------------------------------------------------------
    def _build_tree_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        canvas_card = Card(tab, "Tree View")
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        canvas_card.body.grid_rowconfigure(0, weight=1)
        self.tree_canvas = TreeCanvas(canvas_card.body)
        self.tree_canvas.grid(row=0, column=0, sticky="nsew")
        self.traversal_label = ctk.CTkLabel(canvas_card.body, text="Traversal: -",
                                            font=theme.FONT_MONO, text_color=theme.ACCENT,
                                            anchor="w", wraplength=700, justify="left")
        self.traversal_label.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        side = self.make_side_panel(300)
        side.grid(row=0, column=1, sticky="ns")

        build = Card(side, "Build Tree")
        build.pack(fill="x", pady=(0, 10))
        self.tree_type = LabeledCombo(build.body, "Tree type", ["Binary Search Tree",
                                                                 "Red-Black Tree"])
        self.tree_type.grid(row=0, column=0, sticky="ew", pady=3)
        self.values_in = LabeledEntry(build.body, "Values (comma separated)")
        self.values_in.set(", ".join(str(v) for v in sample_data.get_sample_bst_values()))
        self.values_in.grid(row=1, column=0, sticky="ew", pady=3)
        primary_button(build.body, "Build Tree", self.on_build_tree
                       ).grid(row=2, column=0, sticky="ew", pady=(8, 3))

        trav = Card(side, "Traversals")
        trav.pack(fill="x", pady=(0, 10))
        for i, order in enumerate(["Inorder", "Preorder", "Postorder"]):
            ghost_button(trav.body, order, lambda o=order: self.on_traverse(o)
                         ).grid(row=i, column=0, sticky="ew", pady=3)

        logs = Card(side, "Tree Log")
        logs.pack(fill="x")
        self.tree_log = LogPanel(logs.body, height=140)
        self.tree_log.grid(row=0, column=0, sticky="ew")

    def on_build_tree(self):
        try:
            values = [int(v) for v in self.values_in.get().split(",") if v.strip()]
        except ValueError:
            self.tree_log.write("Values must be whole numbers separated by commas.", "warning")
            return
        if self.tree_type.get().startswith("Red"):
            root = self.backend.build_red_black_tree(values)
        else:
            root = self.backend.build_bst(values)
        self.tree_canvas.set_tree(root)
        self.traversal_label.configure(text="Traversal: -")
        self.tree_log.write(f"{self.tree_type.get()} built with {len(values)} values.", "success")

    def on_traverse(self, order):
        values = self.backend.traverse_tree(order.lower())
        self.tree_canvas.highlight(values)
        self.traversal_label.configure(text=f"{order}: " + " -> ".join(map(str, values)))
        self.tree_log.write(f"{order} traversal done.", "accent")

    def on_show(self):
        if not self.tree_canvas.root_node:
            self.on_build_tree()
