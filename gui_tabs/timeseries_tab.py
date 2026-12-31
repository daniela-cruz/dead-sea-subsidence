
import tkinter as tk
from tkinter import ttk

from gui_tabs.base_tab import BaseTab
from timeseries import run_analysis


class TimeSeriesTab(BaseTab):
    """Interactive deformation time-series analysis."""

    def __init__(self, parent, status_callback):

        super().__init__(parent, status_callback)

        self.min_coherence = tk.DoubleVar(value=0.5)

        self.create_description()
        self.create_controls()
        self.create_results_table()
        self.create_plot_area()

    def create_description(self):

        ttk.Label(
            self,
            text=(
                "Investigate how measurement quality "
                "affects estimated deformation rates "
                "using linear regression."
            ),
            wraplength=800
        ).pack(anchor="w", pady=(0, 10))

    def create_controls(self):

        controls = ttk.LabelFrame(
            self,
            text="Analysis parameters",
            padding=10
        )

        controls.pack(fill="x")

        controls.columnconfigure(1, weight=1)

        ttk.Label(
            controls,
            text="Minimum coherence"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5
        )

        tk.Scale(
            controls,
            variable=self.min_coherence,
            from_=0.0,
            to=1.0,
            resolution=0.05,
            orient=tk.HORIZONTAL,
            showvalue=True
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=10
        )

        ttk.Button(
            controls,
            text="Run analysis",
            command=self.run
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(10, 0)
        )

    def create_results_table(self):

        frame = ttk.LabelFrame(
            self,
            text="Estimated deformation rates",
            padding=5
        )

        frame.pack(fill="x", pady=10)

        columns = (
            "site",
            "n",
            "rate_mm_day",
            "intercept_mm",
            "r_squared"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=3
        )

        headings = {
            "site": "Site",
            "n": "Measurements",
            "rate_mm_day": "Rate (mm/day)",
            "intercept_mm": "Intercept (mm)",
            "r_squared": "R²"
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

        self.table.pack(fill="x")

    def update_table(self, results):

        for item in self.table.get_children():
            self.table.delete(item)

        for row in results.itertuples(index=False):

            self.table.insert(
                "",
                "end",
                values=(
                    row.site,
                    row.n,
                    f"{row.rate_mm_day:.3f}",
                    f"{row.intercept_mm:.3f}",
                    f"{row.r_squared:.3f}"
                )
            )

    def run(self):

        try:

            coherence = self.min_coherence.get()

            self.set_status(
                "Running time-series analysis..."
            )

            results, figure = run_analysis(
                min_coherence=coherence,
                save=True
            )

            self.display_figure(figure)

            self.update_table(results)

            if results.empty:

                self.set_status(
                    "Insufficient valid measurements "
                    f"| Coherence: {coherence:.2f}"
                )

            else:

                self.set_status(
                    "Time-series analysis completed "
                    f"| Coherence: {coherence:.2f} "
                    f"| Valid sites: {len(results)}"
                )

        except Exception as error:

            self.show_error(error)
