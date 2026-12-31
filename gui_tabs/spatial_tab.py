
import tkinter as tk
from tkinter import ttk

from gui_tabs.base_tab import BaseTab

from generate_data import generate_all
from analyze import run_analysis
from data_preview import run_preview, load_preview_data
from paths import DATA_DIR


class SpatialTab(BaseTab):
    """Spatial deformation analysis interface."""

    def __init__(self, parent, status_callback):

        super().__init__(parent, status_callback)

        self.create_description()
        self.create_controls()
        self.create_metadata_panel()
        self.create_statistics()
        self.create_plot_area()

    def create_description(self):

        ttk.Label(
            self,
            text=(
                "Analyze synthetic line-of-sight (LOS) "
                "displacement within a region of interest."
            ),
            wraplength=800
        ).pack(anchor="w", pady=(0, 10))

    def create_controls(self):

        controls = ttk.Frame(self)
        controls.pack(fill="x")

        ttk.Button(
            controls,
            text="Generate synthetic data",
            command=self.generate_data
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            controls,
            text="Run analysis",
            command=self.analyze
        ).pack(side=tk.LEFT)

    def create_metadata_panel(self):
        """Create a compact input metadata panel."""

        frame = ttk.LabelFrame(
            self,
            text="Input data properties",
            padding=8
        )

        frame.pack(fill="x", pady=(10, 0))

        self.metadata_text = tk.StringVar(
            value=(
                "Generate synthetic data "
                "to inspect input properties."
            )
        )

        ttk.Label(
            frame,
            textvariable=self.metadata_text,
            wraplength=780
        ).pack(anchor="w")

    def update_metadata(self, metadata):
        """Display metadata read from the actual input files."""

        text = (
            f"Raster: {metadata['width']} × "
            f"{metadata['height']} pixels"
            f"  |  Resolution: "
            f"{metadata['resolution_x']:g} × "
            f"{metadata['resolution_y']:g} m"
            f"  |  CRS: {metadata['crs']}\n"
            f"Valid pixels: {metadata['valid_pixels']}/"
            f"{metadata['total_pixels']}"
            f"  |  NoData: {metadata['nodata']:g}"
            f"  |  ROI polygons: {metadata['polygon_count']}"
        )

        self.metadata_text.set(text)

    def create_statistics(self):

        frame = ttk.LabelFrame(
            self,
            text="Descriptive statistics",
            padding=10
        )

        frame.pack(fill="x", pady=10)

        labels = {
            "count": "Measurements",
            "mean": "Mean (mm)",
            "median": "Median (mm)",
            "std": "Std. deviation (mm)",
            "min": "Minimum (mm)"
        }

        self.stat_vars = {}

        for column, (key, label) in enumerate(
            labels.items()
        ):

            frame.columnconfigure(column, weight=1)

            variable = tk.StringVar(value="--")

            self.stat_vars[key] = variable

            ttk.Label(
                frame,
                text=label
            ).grid(
                row=0,
                column=column,
                padx=5
            )

            ttk.Label(
                frame,
                textvariable=variable,
                font=("Segoe UI", 16, "bold")
            ).grid(
                row=1,
                column=column,
                padx=5,
                pady=5
            )

    def generate_data(self):

        try:

            self.set_status(
                "Generating synthetic spatial data..."
            )

            generate_all()

            self.clear_figure()

            for variable in self.stat_vars.values():
                variable.set("--")

            metadata, figure = run_preview()

            self.update_metadata(metadata)
            self.display_figure(figure)

            self.set_status(
                "Synthetic data generated successfully. "
                "Input preview ready. "
                "Run analysis to calculate statistics."
            )

        except Exception as error:

            self.show_error(error)

    def analyze(self):

        try:

            self.set_status(
                "Running spatial deformation analysis..."
            )

            required_files = [
                DATA_DIR / "displacement.tif",
                DATA_DIR / "subsidence.gpkg"
            ]

            if not all(
                path.exists() for path in required_files
            ):
                generate_all()

            _, _, _, metadata = load_preview_data()

            self.update_metadata(metadata)

            statistics, figure = run_analysis()

            self.display_figure(figure)

            for key, value in statistics.items():

                if key == "count":
                    formatted = str(value)
                else:
                    formatted = f"{value:.2f}"

                self.stat_vars[key].set(formatted)

            self.set_status(
                "Spatial analysis completed successfully."
            )

        except Exception as error:

            self.show_error(error)
