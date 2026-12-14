'''
    Measure the displacement in the known center of the small sinkhole (not the pixel of minimal value throughout the entire raster)
'''
from pathlib import Path

import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt

from shapely.geometry import Point
from rasterio.transform import from_origin
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent

from filters import gaussian_denoise


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# 1. Generate data:
rng = np.random.default_rng(42) # Pseudo random numbers

# Generate a spatial grid
rows, cols = np.indices((80, 100))

# Broad deformation feature
large_feature = -30 * np.exp(
    -((cols - 30)**2 + (rows - 30)**2)
    / (2 * 6**2)
)

# Small deformation feature
small_feature = -25 * np.exp(
    -((cols - 67)**2 + (rows - 53)**2)
    / (2 * 1.5**2)
)

truth = large_feature + small_feature

# Add measurement noise
noise = rng.normal(0, 5, truth.shape)
measured = truth + noise

# Simulate missing measurements
measured[rng.random(truth.shape) < 0.04] = np.nan
measured[:, 92:] = np.nan

# Keep the small feature's center valid
measured[53, 67] = truth[53, 67] + 2

valid = np.isfinite(measured)

transform = from_origin(
    190000, 600000, 3, 3
)

# 2. Generate polygons:
radius = 6 # radius of a circle the polygon is vectored in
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
        ).buffer(radius)
    ],
    crs="EPSG:2039"
)

inside = geometry_mask(
    polygons.geometry,
    out_shape=truth.shape,
    transform=transform,
    invert=True
)

# 3. Compare between filter levels:

sigmas = [0, 0.5, 1, 2, 3]
threshold = -5

B = inside & valid

results = {}

print(
    f"{'Sigma':>6} "
    f"{'RMSE':>10} "
    f"{'Small peak':>12} "
    f"{'IoU':>10}"
)

for sigma in sigmas:

    if sigma == 0:
        filtered = measured.copy()
    else:
        filtered = gaussian_denoise(
            measured, sigma=sigma
        )

    A = valid & (filtered < threshold)

    intersection = np.count_nonzero(A & B)
    union = np.count_nonzero(A | B)

    iou = intersection / union if union else np.nan

    rmse = np.sqrt(
        np.mean(
            (filtered[valid] - truth[valid])**2
        )
    )

    small_peak = filtered[53, 67]

    results[sigma] = filtered # save results in a dictionary "results[sigma]"
    

    print(
        f"{sigma:6.1f} "
        f"{rmse:10.3f} "
        f"{small_peak:12.3f} "
        f"{iou:10.3f}"
    )

# 4. Display results:

fig, axes = plt.subplots(
    1, 3,
    figsize=(12, 4),
    layout="constrained"
)

fields = [
    truth,
    measured,
    results[1]
]

titles = [
    "True field",
    "Measurements",
    "Filtered (sigma=1)"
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

fig.savefig(
    OUTPUT_DIR / "filter_comparison.png",
    dpi=200
)

plt.close(fig)
