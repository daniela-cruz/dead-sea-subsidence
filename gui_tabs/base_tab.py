
import tkinter as tk
from tkinter import ttk, messagebox

# import matplotlib.pyplot as plt

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk
)


class BaseTab(ttk.Frame):
    """Shared functionality for scientific analysis tabs."""

    def __init__(self, parent, status_callback):

        super().__init__(parent, padding=10)

        self.status_callback = status_callback

        self.figure = None
        self.canvas = None
        self.toolbar = None

    def create_plot_area(self):
        """Create a container for the Matplotlib figure."""

        self.plot_frame = ttk.Frame(self)

        self.plot_frame.pack(
            fill="both",
            expand=True,
            pady=10
        )

    # def clear_figure(self):
    #     """Remove the previous figure and release resources."""

    #     if self.toolbar is not None:
    #         self.toolbar.destroy()
    #         self.toolbar = None

    #     if self.canvas is not None:
    #         self.canvas.get_tk_widget().destroy()
    #         self.canvas = None

    #     if self.figure is not None:
    #         plt.close(self.figure)
    #         self.figure = None


        
    def clear_figure(self):
        """Remove the previous figure and release GUI resources."""

        if self.canvas is not None:
            self.canvas.toolbar = None

        if self.toolbar is not None:
            self.toolbar.destroy()
            self.toolbar = None

        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        self.figure = None



    def display_figure(self, figure):
        """Embed a Matplotlib figure inside the tab."""

        self.clear_figure()

        self.figure = figure

        self.canvas = FigureCanvasTkAgg(
            figure,
            master=self.plot_frame
        )

        self.toolbar = NavigationToolbar2Tk(
            self.canvas,
            self.plot_frame,
            pack_toolbar=False
        )

        self.toolbar.update()
        self.toolbar.pack(
            side=tk.BOTTOM,
            fill=tk.X
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.canvas.draw()

    def set_status(self, message):
        """Forward a status message to the main window."""

        self.status_callback(message)

    def show_error(self, error):
        """Display an error without closing the application."""

        self.set_status(f"Error: {error}")

        messagebox.showerror(
            "Analysis error",
            str(error),
            parent=self
        )
