
"""
Synthetic spatial deformation and noise-filtering experiment.

The experiment evaluates Gaussian filtering of synthetic
LOS displacement measurements using:

- Root Mean Square Error (RMSE)
- Preservation of a small deformation feature
- Intersection over Union (IoU)
- Pixel-based detection classification

The synthetic reference polygons provide spatial
evaluation targets rather than exact physical boundaries.
"""

import numpy as np
import geopandas as gpd

from shapely.geometry import Point

from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent

from matplotlib.figure import Figure
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.ticker import MaxNLocator
from matplotlib.patches import Patch

from filters import gaussian_denoise

from detection import (
    classify_detection,
    calculate_detection_metrics
)

from paths import OUTPUT_DIR, ensure_directories


DEFAULT_SIGMAS = (0, 0.5, 1, 2, 3)
DEFAULT_THRESHOLD = -5.0

SMALL_FEATURE_CENTER = (53, 67)


# Colors follow the integer classification codes
# defined in detection.py.
DETECTION_COLORS = [
    "#e5e7eb",  # True negative
    "#3b9b76",  # True positive
    "#e59b48",  # False positive
    "#6d9fd5",  # False negative
    "#414141"   # NoData
]

DETECTION_LABELS = [
    "TN",
    "TP",
    "FP",
    "FN",
    "NoData"
]


def generate_fields(seed=42):
    """
    Generate synthetic displacement and noisy measurements.

    Two Gaussian deformation features represent spatial
    signals with different characteristic length scales.

    A fixed random seed ensures reproducibility.
    """

    rng = np.random.default_rng(seed)

    rows, cols = np.indices((80, 100))

    large_feature = -30 * np.exp(
        -(
            (cols - 30)**2 +
            (rows - 30)**2
        ) / (2 * 6**2)
    )

    small_feature = -25 * np.exp(
        -(
            (cols - 67)**2 +
            (rows - 53)**2
        ) / (2 * 1.5**2)
    )

    truth = large_feature + small_feature

    noise = rng.normal(
        0,
        5,
        size=truth.shape
    )

    measured = truth + noise

    # Simulate randomly missing measurements.
    missing = rng.random(truth.shape) < 0.04

    measured[missing] = np.nan

    # Simulate an extended region without valid coverage.
    measured[:, 92:] = np.nan

    # Preserve a controlled measurement at the center
    # of the small deformation feature.
    measured[SMALL_FEATURE_CENTER] = (
        truth[SMALL_FEATURE_CENTER] + 2
    )

    transform = from_origin(
        190000,
        600000,
        3,
        3
    )

    return truth, measured, transform


def generate_polygons():
    """
    Create synthetic spatial reference regions.

    Polygon positions are deliberately offset from the
    Gaussian feature centers to represent imperfect
    spatial reference information.
    """

    polygons = gpd.GeoDataFrame(
        {"id": [1, 2]},
        geometry=[
            Point(
                190000 + 3 * 33.5,
                600000 - 3 * 30.5
            ).buffer(24),

            Point(
                190000 + 3 * 68.5,
                600000 - 3 * 53.5
            ).buffer(6)
        ],
        crs="EPSG:2039"
    )

    return polygons


def evaluate_filter(
    truth,
    measured,
    inside,
    sigma,
    threshold
):
    """
    Evaluate filtering and spatial detection performance.

    Returns
    -------
    filtered : numpy.ndarray
        Filtered LOS displacement field.

    classification : numpy.ndarray
        Pixel classification relative to reference regions.

    metrics : dict
        Filtering and detection performance metrics.
    """

    if sigma < 0:
        raise ValueError("Sigma must be non-negative.")

    valid = np.isfinite(measured)

    # Sigma = 0 provides an unfiltered baseline.
    if sigma == 0:
        filtered = measured.copy()
    else:
        filtered = gaussian_denoise(
            measured,
            sigma=sigma
        )

    classification = classify_detection(
        filtered,
        inside,
        valid,
        threshold
    )

    detection_metrics = calculate_detection_metrics(
        classification
    )

    # Evaluate reconstruction error only at locations
    # where valid measurements are available.
    rmse = np.sqrt(
        np.mean(
            (filtered[valid] - truth[valid])**2
        )
    )

    # Measure attenuation of the small spatial feature.
    small_peak = filtered[SMALL_FEATURE_CENTER]

    metrics = {
        "sigma": float(sigma),
        "rmse": float(rmse),
        "small_peak": float(small_peak),
        **detection_metrics
    }

    return filtered, classification, metrics



def configure_map_axis(ax, polygons):
    """Apply compact and consistent spatial formatting."""

    polygons.boundary.plot(
        ax=ax,
        color="black",
        linewidth=1
    )

    ax.set_xlabel("Easting (m)", fontsize=9)
    ax.set_ylabel("Northing (m)", fontsize=9)

    ax.ticklabel_format(
        style="plain",
        useOffset=True
    )

    ax.xaxis.set_major_locator(
        MaxNLocator(nbins=3)
    )

    ax.yaxis.set_major_locator(
        MaxNLocator(nbins=3)
    )

    ax.tick_params(
        axis="both",
        labelsize=8
    )

    ax.xaxis.get_offset_text().set_fontsize(8)
    ax.yaxis.get_offset_text().set_fontsize(8)


def create_figure(
    truth,
    measured,
    filtered,
    classification,
    transform,
    polygons,
    sigma,
    threshold
):
    """
    Create displacement and detection comparison maps.

    A common displacement color scale is used for the
    three continuous fields to support direct comparison.

    The classification map uses discrete colors because
    its integer values represent categories, not physical
    displacement magnitudes.
    """

    fig = Figure(
        figsize=(11, 8),
        layout="constrained"
    )

    axes = fig.subplots(2, 2)

    displacement_axes = [
        axes[0, 0],
        axes[0, 1],
        axes[1, 0]
    ]

    fields = [
        truth,
        measured,
        filtered
    ]

    titles = [
        "True field",
        "Measurements",
        f"Filtered (sigma={sigma:g})"
    ]

    # Use a separate color for missing measurements.
    from matplotlib import colormaps

    displacement_cmap = colormaps["RdBu"].copy()
    displacement_cmap.set_bad("#414141")

    for ax, field, title in zip(
        displacement_axes,
        fields,
        titles
    ):

        image = ax.imshow(
            np.ma.masked_invalid(field),
            extent=plotting_extent(
                field,
                transform
            ),
            cmap=displacement_cmap,
            vmin=-35,
            vmax=35,
            interpolation="nearest"
        )

        ax.set_title(title, fontsize=11)

        configure_map_axis(ax, polygons)

    fig.colorbar(
        image,
        ax=displacement_axes,
        label="LOS displacement (mm)",
        shrink=0.8
    )

    # A discrete colormap prevents interpolation between
    # unrelated integer classification categories.
    detection_cmap = ListedColormap(
        DETECTION_COLORS
    )

    detection_norm = BoundaryNorm(
        np.arange(-0.5, 5.5, 1),
        detection_cmap.N
    )

    detection_ax = axes[1, 1]

    detection_ax.imshow(
        classification,
        extent=plotting_extent(
            classification,
            transform
        ),
        cmap=detection_cmap,
        norm=detection_norm,
        interpolation="nearest"
    )

    detection_ax.set_title(
        f"Detection (threshold={threshold:g} mm)",
        fontsize=11
    )

    configure_map_axis(
        detection_ax,
        polygons
    )

    legend_handles = [
        Patch(
            facecolor=color,
            edgecolor="gray",
            label=label
        )
        for color, label in zip(
            DETECTION_COLORS,
            DETECTION_LABELS
        )
    ]

    detection_ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.30),
        ncol=3,
        fontsize=8,
        frameon=False
    )

    return fig


def run_experiment(
    sigma=1.0,
    threshold=DEFAULT_THRESHOLD,
    save=True
):
    """
    Run the reproducible spatial filtering experiment.

    The selected sigma determines the displayed filtered
    field and classification map.

    All standard sigma values are evaluated for comparison.
    """

    ensure_directories()

    truth, measured, transform = generate_fields()

    polygons = generate_polygons()

    inside = geometry_mask(
        polygons.geometry,
        out_shape=truth.shape,
        transform=transform,
        invert=True
    )

    sigmas = sorted(
        set(DEFAULT_SIGMAS + (sigma,))
    )

    results = []

    selected_filtered = None
    selected_classification = None

    for current_sigma in sigmas:

        filtered, classification, metrics = (
            evaluate_filter(
                truth,
                measured,
                inside,
                current_sigma,
                threshold
            )
        )

        results.append(metrics)

        if current_sigma == sigma:

            selected_filtered = filtered
            selected_classification = classification

    fig = create_figure(
        truth,
        measured,
        selected_filtered,
        selected_classification,
        transform,
        polygons,
        sigma,
        threshold
    )

    if save:

        fig.savefig(
            OUTPUT_DIR / "filter_comparison.png",
            dpi=200
        )

    return results, fig


def main():
    """Run the experiment from the command line."""

    results, _ = run_experiment()

    print(
        f"{'Sigma':>6}"
        f"{'RMSE':>10}"
        f"{'Small peak':>13}"
        f"{'IoU':>10}"
        f"{'TP':>8}"
        f"{'FP':>8}"
        f"{'FN':>8}"
    )

    for row in results:

        print(
            f"{row['sigma']:6.1f}"
            f"{row['rmse']:10.3f}"
            f"{row['small_peak']:13.3f}"
            f"{row['iou']:10.3f}"
            f"{row['tp']:8d}"
            f"{row['fp']:8d}"
            f"{row['fn']:8d}"
        )


if __name__ == "__main__":
    main()
