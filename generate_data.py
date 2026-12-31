
import numpy as np
import rasterio
import geopandas as gpd

from rasterio.transform import from_origin
from shapely.geometry import box

from paths import DATA_DIR, ensure_directories


def generate_raster():
    """Generate a synthetic LOS displacement raster."""

    data = np.array([
        [-9999, -2, -1, -3, -1, -2, -1],
        [-2, -3, -5, -7, -3, -2,  0],
        [-1, -5,-12,-19,-11, -4, -1],
        [-2, -7,-20,-31,-18, -6, -2],
        [ 0, -4,-11,-18,-12, -5, -1],
        [-1, -2, -4, -6, -4, -2, -1]
    ], dtype=np.float32)

    transform = from_origin(
        190000, 600000,
        3, 3
    )

    raster_path = DATA_DIR / "displacement.tif"

    with rasterio.open(
        raster_path,
        "w",
        driver="GTiff",
        height=data.shape[0],
        width=data.shape[1],
        count=1,
        dtype=data.dtype,
        crs="EPSG:2039",
        transform=transform,
        nodata=-9999
    ) as dst:

        dst.write(data, 1)
        dst.set_band_description(
            1, "LOS displacement (mm)"
        )

    return raster_path


def generate_polygon():
    """Generate a synthetic subsidence region."""

    polygon = box(
        190006, 599985,
        190015, 599994
    )

    gdf = gpd.GeoDataFrame(
        {"id": ["P1"]},
        geometry=[polygon],
        crs="EPSG:2039"
    )

    polygon_path = DATA_DIR / "subsidence.gpkg"

    gdf.to_file(
        polygon_path,
        driver="GPKG",
        index=False
    )

    return polygon_path


def generate_all():
    """Generate all synthetic spatial datasets."""

    ensure_directories()

    raster_path = generate_raster()
    polygon_path = generate_polygon()

    return raster_path, polygon_path


def main():

    raster_path, polygon_path = generate_all()

    print(f"Raster generated: {raster_path}")
    print(f"Polygon generated: {polygon_path}")


if __name__ == "__main__":
    main()
