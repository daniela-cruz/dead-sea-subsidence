
from pathlib import Path

import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.plot import show
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)


def main():

    polygons = gpd.read_file(
        DATA_DIR / "subsidence.gpkg"
    )

    fig, ax = plt.subplots(figsize=(8, 7))

    with rasterio.open(
        DATA_DIR / "displacement.tif"
    ) as src:

        polygons = polygons.to_crs(src.crs)

        clipped, transform = mask(
            src,
            [polygons.geometry.iloc[0]],
            crop=True,
            filled=False,
            indexes=1
        )

        values = clipped.compressed()
        values = values[np.isfinite(values)]

        if values.size == 0:
            print("No valid measurements")
            return

        print(f"Count:  {values.size}")
        print(f"Mean:   {values.mean():.2f} mm")
        print(f"Median: {np.median(values):.2f} mm")
        print(f"Std:    {values.std():.2f} mm")
        print(f"Min:    {values.min():.2f} mm")

        show(
            src.read(1, masked=True),
            transform=src.transform,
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

    fig.savefig(
        OUTPUT_DIR / "deformation_map.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.show()


if __name__ == "__main__":
    main()
