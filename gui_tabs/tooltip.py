
"""
Reusable tooltip component for Tkinter widgets.

Displays contextual help after a short mouse-hover delay.
Pending callbacks are cancelled when the pointer leaves
or the associated widget is destroyed.
"""

import tkinter as tk


class ToolTip:
    """Attach a delayed tooltip to a Tkinter widget."""

    def __init__(self, widget, text, delay=500):

        self.widget = widget
        self.text = text
        self.delay = delay

        self.window = None
        self.after_id = None

        widget.bind("<Enter>", self.schedule, add="+")
        widget.bind("<Leave>", self.hide, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")
        widget.bind("<Destroy>", self.hide, add="+")

    def schedule(self, event=None):
        """Schedule tooltip creation after a short delay."""

        self.hide()

        self.after_id = self.widget.after(
            self.delay,
            self.show
        )

    def show(self):
        """Display a small borderless help window."""

        self.after_id = None

        if self.window is not None:
            return

        x = self.widget.winfo_rootx()
        y = (
            self.widget.winfo_rooty()
            + self.widget.winfo_height()
            + 5
        )

        self.window = tk.Toplevel(self.widget)
        self.window.wm_overrideredirect(True)

        label = tk.Label(
            self.window,
            text=self.text,
            background="#fffbdc",
            foreground="#202020",
            relief="solid",
            borderwidth=1,
            font=("Segoe UI", 9),
            padx=8,
            pady=5
        )

        label.pack()

        self.window.update_idletasks()

        # Keep the tooltip within the screen boundaries.
        width = self.window.winfo_reqwidth()

        x = max(
            0,
            min(x, self.widget.winfo_screenwidth() - width)
        )

        self.window.wm_geometry(f"+{x}+{y}")

    def hide(self, event=None):
        """Cancel pending callbacks and remove the tooltip."""

        if self.after_id is not None:

            self.widget.after_cancel(self.after_id)
            self.after_id = None

        if self.window is not None:

            self.window.destroy()
            self.window = None
