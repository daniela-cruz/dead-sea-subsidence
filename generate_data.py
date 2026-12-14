

# Raster imports
import numpy as np
import rasterio
from rasterio.transform import from_origin

# Polygon imports
import geopandas as gpd
from shapely.geometry import box

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

# Raster map:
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

with rasterio.open(
    DATA_DIR / "displacement.tif",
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
    dst.set_band_description(1, "LOS displacement (mm)")

# Polygon:
polygon = box(
    190006, 599985,
    190015, 599994
)

# Create GeoDataFrame:
gdf = gpd.GeoDataFrame(
    {"id": ["P1"]},
    geometry=[polygon],
    crs="EPSG:2039"
)

# Save polygon to GeoPackage file
gdf.to_file(
    DATA_DIR / "subsidence.gpkg",
    driver="GPKG",
    index=False
)