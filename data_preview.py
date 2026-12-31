
import numpy as np
import geopandas as gpd
import rasterio

from matplotlib.figure import Figure
from rasterio.plot import show
from matplotlib.ticker import MaxNLocator

from paths import DATA_DIR


def load_preview_data():
    """Load synthetic input data and inspect its metadata."""

    raster_path = DATA_DIR / "displacement.tif"
    polygon_path = DATA_DIR / "subsidence.gpkg"

    polygons = gpd.read_file(polygon_path)

    with rasterio.open(raster_path) as src:

        raster = src.read(1, masked=True)
        transform = src.transform

        polygons = polygons.to_crs(src.crs)

        values = raster.compressed()

        metadata = {
            "width": src.width,
            "height": src.height,
            "resolution_x": src.res[0],
            "resolution_y": src.res[1],
            "crs": src.crs.to_string(),
            "nodata": src.nodata,
            "total_pixels": src.width * src.height,
            "valid_pixels": int(
                np.count_nonzero(np.isfinite(values))
            ),
            "polygon_count": len(polygons)
        }

    return raster, transform, polygons, metadata


def create_preview_figure(raster, transform, polygons):
    """Visualize the input raster before statistical analysis."""

    fig = Figure(
        figsize=(8, 6),
        layout="constrained"
    )

    ax = fig.add_subplot(111)

    show(
        raster,
        transform=transform,
        ax=ax,
        cmap="RdBu",
        vmin=-32,
        vmax=32,
        interpolation="nearest"
    )

    polygons.boundary.plot(
        ax=ax,
        color="black",
        linewidth=2
    )

    fig.colorbar(
        ax.images[0],
        ax=ax,
        label="LOS displacement (mm)",
        shrink=0.85
    )

    ax.set_title("Synthetic input raster and region of interest")
    ax.set_xlabel("Easting (m)")
    ax.set_ylabel("Northing (m)")

    ax.ticklabel_format(
        style="plain",
        useOffset=False
    )

    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5))

    return fig


def run_preview():
    """Return input metadata and a standalone preview figure."""

    raster, transform, polygons, metadata = load_preview_data()

    figure = create_preview_figure(
        raster,
        transform,
        polygons
    )

    return metadata, figure
