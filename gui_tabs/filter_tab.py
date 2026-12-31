
import tkinter as tk
from tkinter import ttk

from gui_tabs.base_tab import BaseTab
from spatial_experiment import run_experiment


class FilterTab(BaseTab):
    """Interactive spatial filtering experiment."""

    def __init__(self, parent, status_callback):

        super().__init__(parent, status_callback)

        self.sigma = tk.DoubleVar(value=1.0)
        self.threshold = tk.DoubleVar(value=-5.0)

        self.create_description()
        self.create_controls()
        self.create_results_table()
        self.create_plot_area()

    def create_description(self):

        ttk.Label(
            self,
            text=(
                "Investigate the trade-off between noise "
                "reduction and preservation of spatial "
                "deformation features."
            ),
            wraplength=800
        ).pack(anchor="w", pady=(0, 10))

    def create_controls(self):

        controls = ttk.LabelFrame(
            self,
            text="Experiment parameters",
            padding=10
        )

        controls.pack(fill="x")

        controls.columnconfigure(1, weight=1)

        self.create_slider(
            controls,
            row=0,
            label="Gaussian sigma (pixels)",
            variable=self.sigma,
            minimum=0,
            maximum=3,
            step=0.5
        )

        self.create_slider(
            controls,
            row=1,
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
        ).grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(10, 0)
        )

    def create_slider(
        self,
        parent,
        row,
        label,
        variable,
        minimum,
        maximum,
        step
    ):

        ttk.Label(
            parent,
            text=label
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=5
        )

        slider = tk.Scale(
            parent,
            variable=variable,
            from_=minimum,
            to=maximum,
            resolution=step,
            orient=tk.HORIZONTAL,
            showvalue=True
        )

        slider.grid(
            row=row,
            column=1,
            sticky="ew",
            padx=10
        )

    def create_results_table(self):

        frame = ttk.LabelFrame(
            self,
            text="Filter performance metrics",
            padding=5
        )

        frame.pack(fill="x", pady=10)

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

        headings = {
            "sigma": "Sigma (pixels)",
            "rmse": "RMSE (mm)",
            "small_peak": "Small peak (mm)",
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
                width=130
            )

        self.table.tag_configure(
            "selected_sigma",
            background="#dcebf5"
        )

        self.table.pack(fill="x")

    def update_table(self, results, sigma):

        for item in self.table.get_children():
            self.table.delete(item)

        for row in results:

            tags = ()

            if row["sigma"] == sigma:
                tags = ("selected_sigma",)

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

            self.set_status(
                f"Experiment completed | "
                f"Sigma: {sigma:g} pixels | "
                f"Threshold: {threshold:g} mm"
            )

        except Exception as error:

            self.show_error(error)
