
"""
Scientific help window for the spatial filtering experiment.

Provides accessible explanations of detection categories,
filtering parameters and quantitative performance metrics.

The help window is non-modal, allowing users to inspect
the explanations while interacting with the experiment.
"""

import tkinter as tk
from tkinter import ttk

from spatial_experiment import (
    DETECTION_COLORS,
    DETECTION_LABELS
)


CATEGORY_DESCRIPTIONS = {
    "TP": (
        "True Positive (TP)",
        "A detected pixel inside a reference region."
    ),
    "FP": (
        "False Positive (FP)",
        "A detected pixel outside the reference regions."
    ),
    "FN": (
        "False Negative (FN)",
        "A reference pixel missed by the detection algorithm."
    ),
    "TN": (
        "True Negative (TN)",
        "A valid background pixel that was not detected."
    ),
    "NoData": (
        "NoData",
        "A missing or invalid measurement excluded "
        "from evaluation."
    )
}


METRIC_DESCRIPTIONS = {
    "Gaussian sigma": (
        "Controls the spatial smoothing scale in pixels. "
        "Increasing sigma reduces noise but may suppress "
        "small deformation features."
    ),
    "Detection threshold": (
        "A valid pixel is detected when its filtered LOS "
        "displacement is below the selected threshold."
    ),
    "RMSE (mm)": (
        "Root Mean Square Error measures reconstruction "
        "error relative to the synthetic true field. "
        "Lower values indicate better reconstruction."
    ),
    "Small peak (mm)": (
        "The filtered displacement at the center of "
        "the small deformation feature. Comparison with "
        "the true peak of -25 mm reveals signal attenuation."
    ),
    "Intersection over Union (IoU)": (
        "IoU = TP / (TP + FP + FN).\n"
        "Measures spatial agreement between detected "
        "and reference regions. A value of 1 indicates "
        "perfect overlap. True negatives and missing "
        "measurements are excluded."
    )
}


class HelpWindow(tk.Toplevel):
    """Non-modal scientific reference window."""

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Understanding the results")
        self.geometry("680x720")
        self.minsize(450, 350)

        self.transient(parent.winfo_toplevel())

        self.create_header()
        self.create_content()
        self.create_footer()

    def create_header(self):

        header = ttk.Frame(self, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Understanding the results",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="Spatial deformation and detection analysis"
        ).pack(anchor="w", pady=(5, 0))

    def create_content(self):
        """Create scrollable scientific explanations."""

        container = ttk.Frame(self, padding=(15, 0))
        container.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(container)
        scrollbar.pack(side=tk.RIGHT, fill="y")

        self.text = tk.Text(
            container,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
            relief="flat",
            background="white",
            foreground="#202020",
            yscrollcommand=scrollbar.set
        )

        self.text.pack(fill="both", expand=True)

        scrollbar.configure(command=self.text.yview)

        self.configure_text_styles()
        self.insert_categories()
        self.insert_metrics()
        self.insert_scientific_note()

        # Prevent accidental modification of help content.
        self.text.configure(state=tk.DISABLED)

    def configure_text_styles(self):

        self.text.tag_configure(
            "heading",
            font=("Segoe UI", 13, "bold"),
            spacing1=10,
            spacing3=8
        )

        self.text.tag_configure(
            "bold",
            font=("Segoe UI", 10, "bold")
        )

        self.text.tag_configure(
            "body",
            spacing3=8
        )

    def insert_categories(self):

        self.text.insert(
            tk.END,
            "Detection categories\n",
            "heading"
        )

        # Reuse the experiment's color definitions so
        # that the help window always matches the map.
        colors = dict(zip(
            DETECTION_LABELS,
            DETECTION_COLORS
        ))

        for key, (title, description) in (
            CATEGORY_DESCRIPTIONS.items()
        ):

            tag = f"category_{key}"

            self.text.tag_configure(
                tag,
                background=colors[key]
            )

            self.text.insert(tk.END, "    ", tag)

            self.text.insert(
                tk.END,
                f"  {title}\n",
                "bold"
            )

            self.text.insert(
                tk.END,
                f"{description}\n\n",
                "body"
            )

    def insert_metrics(self):

        self.text.insert(
            tk.END,
            "Parameters and performance metrics\n",
            "heading"
        )

        for title, description in (
            METRIC_DESCRIPTIONS.items()
        ):

            self.text.insert(
                tk.END,
                f"{title}\n",
                "bold"
            )

            self.text.insert(
                tk.END,
                f"{description}\n\n",
                "body"
            )

    def insert_scientific_note(self):

        self.text.insert(
            tk.END,
            "Scientific interpretation\n",
            "heading"
        )

        self.text.insert(
            tk.END,
            "The reference polygons are synthetic spatial "
            "evaluation targets, not necessarily exact "
            "physical deformation boundaries.\n\n"
            "A lower reconstruction error does not always "
            "imply better detection or better preservation "
            "of small spatial features.",
            "body"
        )

    def create_footer(self):

        footer = ttk.Frame(self, padding=10)
        footer.pack(fill="x")

        ttk.Button(
            footer,
            text="Close",
            command=self.destroy
        ).pack(side=tk.RIGHT)
