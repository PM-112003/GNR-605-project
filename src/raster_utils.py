import rasterio
from rasterio.features import rasterize
import geopandas as gpd
import numpy as np

def rasterize_buildings(dem_path, buildings_path):
    # Load DEM to get transform + shape
    with rasterio.open(dem_path) as src:
        dem_shape = (src.height, src.width)
        transform = src.transform

    # Load buildings
    gdf = gpd.read_file(buildings_path)

    # Prepare shapes (geometry, value)
    shapes = [(geom, 1) for geom in gdf.geometry]

    # Rasterize to match DEM grid
    building_mask = rasterize(
        shapes=shapes,
        out_shape=dem_shape,
        transform=transform,
        fill=0,
        dtype=np.uint8
    )

    return building_mask


def load_dem(dem_path):
    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype("float32")
        transform = src.transform
        crs = src.crs
        shape = (src.height, src.width)
    return dem, transform, crs, shape

def rasterize_building_ids(buildings_gdf, dem_shape, transform):
    """
    Rasterize each building with a unique ID.
    Pixel values = building ID (1..N)
    """
    shapes = []
    for idx, geom in enumerate(buildings_gdf.geometry):
        shapes.append((geom, idx+1))

    id_raster = rasterize(
        shapes=shapes,
        out_shape=dem_shape,
        transform=transform,
        fill=0,
        dtype="int32"
    )

    return id_raster