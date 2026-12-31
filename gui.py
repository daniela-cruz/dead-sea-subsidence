from gui_tabs.timeseries_tab import TimeSeriesTab
from gui_tabs.filter_tab import FilterTab
# import matplotlib.pyplot as plt

import tkinter as tk
from tkinter import ttk

from gui_tabs.spatial_tab import SpatialTab


class Application(tk.Tk):
    """Main application window."""

    def __init__(self):
        super().__init__()

        self.title("Dead Sea Subsidence")
        self.geometry("1200x850")
        self.minsize(850, 600)

        self.status = tk.StringVar(value="Ready")

        self.configure_styles()
        self.create_header()
        self.create_notebook()
        self.create_status_bar()

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def configure_styles(self):
        """Configure application appearance."""

        style = ttk.Style(self)

        style.theme_use("clam")

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 20, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 10)
        )

        style.configure(
            "TNotebook.Tab",
            padding=(18, 10)
        )

        style.configure(
            "TButton",
            padding=8
        )

    def create_header(self):
        """Create the application header."""

        header = ttk.Frame(self, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Synthetic Satellite Deformation Analysis",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text=(
                "Geospatial modeling | Signal processing "
                "| Time-series analysis"
            ),
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(5, 0))

    def create_notebook(self):
        """Create the scientific analysis tabs."""

        self.notebook = ttk.Notebook(self)

        self.notebook.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.spatial_tab = SpatialTab(
            self.notebook,
            self.set_status
        )

        self.filter_tab = FilterTab(
            self.notebook,
            self.set_status
        )

        self.timeseries_tab = TimeSeriesTab(
            self.notebook,
            self.set_status
        )

        self.notebook.add(
            self.spatial_tab,
            text="Spatial Analysis"
        )

        self.notebook.add(
            self.filter_tab,
            text="Noise & Filtering"
        )

        self.notebook.add(
            self.timeseries_tab,
            text="Time Series"
        )

    def create_status_bar(self):
        """Create the bottom status bar."""

        ttk.Separator(
            self,
            orient="horizontal"
        ).pack(fill="x")

        ttk.Label(
            self,
            textvariable=self.status,
            padding=(15, 8)
        ).pack(fill="x")

    def set_status(self, message):
        """Update the application status."""

        self.status.set(message)
        self.update_idletasks()

    
    def on_close(self):
        """Release resources and close the application."""

        self.spatial_tab.clear_figure()
        self.filter_tab.clear_figure()
        self.timeseries_tab.clear_figure()

        # plt.close("all")

        self.quit()
        self.destroy()
