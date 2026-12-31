
"""
Reusable vertically scrollable frame for Tkinter.

A Canvas provides the scrollable viewport, while an
embedded ttk.Frame contains the actual interface widgets.

The content width follows the viewport width, and the
scroll region is updated whenever the content changes.
"""

import tkinter as tk
from tkinter import ttk


class ScrollableFrame(ttk.Frame):
    """A container supporting vertical scrolling."""

    def __init__(self, parent, width=300):

        super().__init__(parent)

        style = ttk.Style(self)
        background = (
            style.lookup("TFrame", "background")
            or "#d9d9d9"
        )

        self.canvas = tk.Canvas(
            self,
            width=width,
            background=background,
            highlightthickness=0,
            borderwidth=0
        )

        self.scrollbar = ttk.Scrollbar(
            self,
            orient=tk.VERTICAL,
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.scrollbar.pack(
            side=tk.RIGHT,
            fill="y"
        )

        self.canvas.pack(
            side=tk.LEFT,
            fill="both",
            expand=True
        )

        # All interface widgets are placed inside
        # this frame rather than directly on the Canvas.
        self.content = ttk.Frame(self.canvas)

        self.content_id = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.canvas.bind(
            "<Configure>",
            self.update_content_width
        )

    def update_scroll_region(self, event=None):
        """Update the boundaries of the scrollable area."""

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def update_content_width(self, event):
        """Keep the content as wide as the viewport."""

        self.canvas.itemconfigure(
            self.content_id,
            width=event.width
        )
