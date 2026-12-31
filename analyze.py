
import numpy as np
import geopandas as gpd
import rasterio
# import matplotlib.pyplot as plt
from matplotlib.figure import Figure # Independent graphic display

from rasterio.mask import mask
from rasterio.plot import show

from paths import DATA_DIR, OUTPUT_DIR, ensure_directories


def load_data():
    """Load spatial data and extract valid measurements."""

    polygons = gpd.read_file(
        DATA_DIR / "subsidence.gpkg"
    )

    with rasterio.open(
        DATA_DIR / "displacement.tif"
    ) as src:

        polygons = polygons.to_crs(src.crs)

        clipped, _ = mask(
            src,
            [polygons.geometry.iloc[0]],
            crop=True,
            filled=False,
            indexes=1
        )

        values = clipped.compressed()
        values = values[np.isfinite(values)]

        raster = src.read(1, masked=True)
        transform = src.transform

    return raster, transform, polygons, values


def calculate_statistics(values):
    """Calculate descriptive statistics."""

    if values.size == 0:
        raise ValueError("No valid measurements")

    return {
        "count": int(values.size),
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "std": float(values.std()),
        "min": float(values.min())
    }


def create_figure(raster, transform, polygons, figure=None):
    """Create the spatial deformation figure."""

    if figure is None:
        figure = Figure(figsize=(8, 7))

    fig = figure
    ax = fig.add_subplot(111)

    show(
        raster,
        transform=transform,
        ax=ax,
        cmap="RdBu",
        vmin=-32,
        vmax=32
    )

    polygons.boundary.plot(
        ax=ax,
        color="black",
        linewidth=2
    )

    fig.colorbar(
        ax.images[0],
        ax=ax,
        label="LOS displacement (mm)"
    )

    ax.set_xlabel("Easting (m)")
    ax.set_ylabel("Northing (m)")
    ax.set_title("Land deformation analysis")

    return fig


def run_analysis(save=True, figure=None):
    """Execute the complete spatial analysis."""

    ensure_directories()

    raster, transform, polygons, values = load_data()

    statistics = calculate_statistics(values)

    fig = create_figure(
        raster,
        transform,
        polygons,
        figure=figure
    )

    if save:
        fig.savefig(
            OUTPUT_DIR / "deformation_map.png",
            dpi=200,
            bbox_inches="tight"
        )

    return statistics, fig



def main():
    """Command-line entry point."""

    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(8, 7))

    try:

        statistics, fig = run_analysis(figure=fig)

        print(f"Count:  {statistics['count']}")
        print(f"Mean:   {statistics['mean']:.2f} mm")
        print(f"Median: {statistics['median']:.2f} mm")
        print(f"Std:    {statistics['std']:.2f} mm")
        print(f"Min:    {statistics['min']:.2f} mm")

        plt.show()

    finally:

        plt.close(fig)



if __name__ == "__main__":
    main()
