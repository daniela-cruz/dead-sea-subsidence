
"""
Interactive interface for the spatial filtering experiment.

A side panel contains experiment parameters and numerical
results, while the main panel is dedicated to visualization.
"""

import tkinter as tk
from tkinter import ttk

from gui_tabs.base_tab import BaseTab
from gui_tabs.help_window import HelpWindow
from gui_tabs.tooltip import ToolTip
from gui_tabs.scrollable_frame import ScrollableFrame

from spatial_experiment import run_experiment


class FilterTab(BaseTab):
    """Interactive spatial filtering and detection analysis."""

    
    def __init__(self, parent, status_callback):

        super().__init__(parent, status_callback)

        self.sigma = tk.DoubleVar(value=1.0)
        self.threshold = tk.DoubleVar(value=-5.0)

        self.help_window = None

        self.create_description()
        self.create_layout()
        self.create_controls()
        self.create_results_table()
        self.create_detection_summary()


    
    def create_description(self):
        """Create a fixed header with contextual help."""

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 10))

        help_button = ttk.Button(
            header,
            text="?",
            width=3,
            command=self.show_help
        )

        help_button.pack(
            side=tk.RIGHT,
            padx=(10, 0)
        )

        ToolTip(
            help_button,
            "Understanding the results"
        )

        ttk.Label(
            header,
            text=(
                "Investigate the trade-off between noise "
                "reduction and preservation of spatial "
                "deformation features."
            ),
            wraplength=500
        ).pack(
            side=tk.LEFT,
            fill="x",
            expand=True
        )


    
    def create_layout(self):
        """Separate scrollable controls from visualization."""

        content = ttk.Frame(self)
        content.pack(fill="both", expand=True)

        # The plot receives additional horizontal space
        # whenever the application window is enlarged.
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # Scrollable sidebar.
        self.scrollable_sidebar = ScrollableFrame(
            content,
            width=300
        )

        self.scrollable_sidebar.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        # Existing controls and tables can continue
        # using self.sidebar as their parent.
        self.sidebar = self.scrollable_sidebar.content

        # The scientific visualization remains independent
        # of the sidebar's scrolling mechanism.
        self.plot_frame = ttk.Frame(content)

        self.plot_frame.grid(
            row=0,
            column=1,
            sticky="nsew"
        )


    def create_controls(self):

        controls = ttk.LabelFrame(
            self.sidebar,
            text="Experiment parameters",
            padding=8
        )

        controls.pack(fill="x")

        self.create_slider(
            controls,
            label="Gaussian sigma (pixels)",
            variable=self.sigma,
            minimum=0,
            maximum=3,
            step=0.5
        )

        self.create_slider(
            controls,
            label="Detection threshold (mm)",
            variable=self.threshold,
            minimum=-30,
            maximum=-1,
            step=1
        )

        ttk.Button(
            controls,
            text="Run experiment",
            command=self.run
        ).pack(fill="x", pady=(8, 0))

    def create_slider(
        self,
        parent,
        label,
        variable,
        minimum,
        maximum,
        step
    ):

        ttk.Label(
            parent,
            text=label
        ).pack(anchor="w", pady=(4, 0))

        tk.Scale(
            parent,
            variable=variable,
            from_=minimum,
            to=maximum,
            resolution=step,
            orient=tk.HORIZONTAL,
            showvalue=True,
            length=240
        ).pack(fill="x")

    def create_results_table(self):

        frame = ttk.LabelFrame(
            self.sidebar,
            text="Filter performance",
            padding=5
        )

        frame.pack(fill="x", pady=(10, 0))

        columns = (
            "sigma",
            "rmse",
            "small_peak",
            "iou"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=6
        )

        # Compact column headings leave more horizontal
        # space for the four scientific maps.
        headings = {
            "sigma": "Sigma",
            "rmse": "RMSE",
            "small_peak": "Peak",
            "iou": "IoU"
        }

        for column in columns:

            self.table.heading(
                column,
                text=headings[column]
            )

            self.table.column(
                column,
                anchor="center",
                width=65,
                minwidth=50,
                stretch=False
            )

        self.table.tag_configure(
            "selected_sigma",
            background="#dcebf5"
        )

        self.table.pack(fill="x")

        ttk.Label(
            frame,
            text="Sigma: pixels | RMSE and Peak: mm",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(5, 0))

    def create_detection_summary(self):
        """Display detection counts for the selected sigma."""

        frame = ttk.LabelFrame(
            self.sidebar,
            text="Selected detection results",
            padding=8
        )

        frame.pack(fill="x", pady=(10, 0))

        self.detection_vars = {}

        labels = {
            "tp": "True positives",
            "fp": "False positives",
            "fn": "False negatives",
            "tn": "True negatives",
            "nodata": "NoData",
            "iou": "IoU"
        }

        frame.columnconfigure(1, weight=1)

        for row, (key, label) in enumerate(labels.items()):

            variable = tk.StringVar(value="--")

            self.detection_vars[key] = variable

            ttk.Label(
                frame,
                text=label
            ).grid(
                row=row,
                column=0,
                sticky="w",
                pady=2
            )

            ttk.Label(
                frame,
                textvariable=variable,
                font=("Segoe UI", 10, "bold")
            ).grid(
                row=row,
                column=1,
                sticky="e",
                padx=(10, 0)
            )

    def update_table(self, results, sigma):

        for item in self.table.get_children():
            self.table.delete(item)

        for row in results:

            tags = (
                ("selected_sigma",)
                if row["sigma"] == sigma
                else ()
            )

            self.table.insert(
                "",
                "end",
                values=(
                    f"{row['sigma']:.1f}",
                    f"{row['rmse']:.3f}",
                    f"{row['small_peak']:.3f}",
                    f"{row['iou']:.3f}"
                ),
                tags=tags
            )

    def update_detection_summary(self, results, sigma):
        """Display metrics from the selected filtering result."""

        selected = next(
            row for row in results
            if row["sigma"] == sigma
        )

        for key, variable in self.detection_vars.items():

            value = selected[key]

            if key == "iou":
                variable.set(f"{value:.3f}")
            else:
                variable.set(str(value))

    def run(self):

        try:

            sigma = self.sigma.get()
            threshold = self.threshold.get()

            self.set_status(
                "Running spatial filtering experiment..."
            )

            results, figure = run_experiment(
                sigma=sigma,
                threshold=threshold,
                save=True
            )

            self.display_figure(figure)

            self.update_table(results, sigma)

            self.update_detection_summary(
                results,
                sigma
            )

            self.set_status(
                f"Experiment completed | "
                f"Sigma: {sigma:g} pixels | "
                f"Threshold: {threshold:g} mm"
            )

        except Exception as error:

            self.show_error(error)

    def show_help(self):
        """Open or focus the scientific help window."""

        # Reuse an existing help window instead of
        # creating duplicate windows on repeated clicks.
        if (
            self.help_window is not None
            and self.help_window.winfo_exists()
        ):
            self.help_window.lift()
            self.help_window.focus_set()
            return

        self.help_window = HelpWindow(self)
