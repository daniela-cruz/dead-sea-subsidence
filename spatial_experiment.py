
import numpy as np
import geopandas as gpd
# import matplotlib.pyplot as plt
from matplotlib.figure import Figure # Independent graphic window

from shapely.geometry import Point
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent

from filters import gaussian_denoise
from paths import OUTPUT_DIR, ensure_directories


DEFAULT_SIGMAS = (0, 0.5, 1, 2, 3)
DEFAULT_THRESHOLD = -5.0
SMALL_FEATURE_CENTER = (53, 67)


def generate_fields(seed=42):
    """Generate synthetic deformation and measurement fields."""

    rng = np.random.default_rng(seed)

    rows, cols = np.indices((80, 100))

    large_feature = -30 * np.exp(
        -((cols - 30)**2 + (rows - 30)**2)
        / (2 * 6**2)
    )

    small_feature = -25 * np.exp(
        -((cols - 67)**2 + (rows - 53)**2)
        / (2 * 1.5**2)
    )

    truth = large_feature + small_feature

    noise = rng.normal(0, 5, truth.shape)
    measured = truth + noise

    measured[rng.random(truth.shape) < 0.04] = np.nan
    measured[:, 92:] = np.nan

    # Keep the small feature's center valid.
    measured[SMALL_FEATURE_CENTER] = (
        truth[SMALL_FEATURE_CENTER] + 2
    )

    transform = from_origin(
        190000, 600000, 3, 3
    )

    return truth, measured, transform


def generate_polygons():
    """Generate synthetic regions of interest."""

    return gpd.GeoDataFrame(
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


def evaluate_filter(
    truth,
    measured,
    inside,
    sigma,
    threshold
):
    """Apply a filter and calculate performance metrics."""

    if sigma < 0:
        raise ValueError("Sigma must be non-negative")

    valid = np.isfinite(measured)

    if sigma == 0:
        filtered = measured.copy()
    else:
        filtered = gaussian_denoise(
            measured, sigma=sigma
        )

    A = valid & (filtered < threshold)
    B = inside & valid

    intersection = np.count_nonzero(A & B)
    union = np.count_nonzero(A | B)

    iou = intersection / union if union else np.nan

    rmse = np.sqrt(
        np.mean(
            (filtered[valid] - truth[valid])**2
        )
    )

    small_peak = filtered[SMALL_FEATURE_CENTER]

    metrics = {
        "sigma": float(sigma),
        "rmse": float(rmse),
        "small_peak": float(small_peak),
        "iou": float(iou)
    }

    return filtered, metrics


def create_figure(
    truth,
    measured,
    filtered,
    transform,
    polygons,
    sigma
):
    """Create the spatial filtering comparison figure."""

    fig = Figure(
        figsize=(12, 4),
        layout="constrained"
    ) # For independent graph window

    axes = fig.subplots(1, 3)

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

    for ax, field, title in zip(axes, fields, titles):

        im = ax.imshow(
            field,
            extent=plotting_extent(field, transform),
            cmap="RdBu",
            vmin=-35,
            vmax=35
        )

        polygons.boundary.plot(
            ax=ax,
            color="black",
            linewidth=1
        )

        ax.set_title(title)
        ax.set_xlabel("Easting (m)")

        ax.ticklabel_format(
            style="plain",
            useOffset=False
        )

    axes[0].set_ylabel("Northing (m)")

    fig.colorbar(
        im,
        ax=axes,
        label="LOS displacement (mm)",
        shrink=0.8
    )

    return fig


def run_experiment(
    sigma=1.0,
    threshold=DEFAULT_THRESHOLD,
    save=True
):
    """Run a spatial filtering experiment."""

    ensure_directories()

    truth, measured, transform = generate_fields()
    polygons = generate_polygons()

    inside = geometry_mask(
        polygons.geometry,
        out_shape=truth.shape,
        transform=transform,
        invert=True
    )

    results = []

    # Include the selected sigma in the comparison.
    sigmas = sorted(set(DEFAULT_SIGMAS + (sigma,)))

    for current_sigma in sigmas:

        filtered, metrics = evaluate_filter(
            truth,
            measured,
            inside,
            current_sigma,
            threshold
        )

        results.append(metrics)

        if current_sigma == sigma:
            selected_field = filtered

    fig = create_figure(
        truth,
        measured,
        selected_field,
        transform,
        polygons,
        sigma
    )

    if save:
        fig.savefig(
            OUTPUT_DIR / "filter_comparison.png",
            dpi=200
        )

    return results, fig


def main():
    """Command-line entry point."""

    results, fig = run_experiment()

    print(
        f"{'Sigma':>6} "
        f"{'RMSE':>10} "
        f"{'Small peak':>12} "
        f"{'IoU':>10}"
    )

    for row in results:

        print(
            f"{row['sigma']:6.1f} "
            f"{row['rmse']:10.3f} "
            f"{row['small_peak']:12.3f} "
            f"{row['iou']:10.3f}"
        )

    # plt.close(fig)



if __name__ == "__main__":
    main()
