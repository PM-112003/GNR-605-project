import numpy as np
import geopandas as gpd

def compute_water_levels(dem, steps=16):
    return np.linspace(dem.min(), dem.max(), steps)

def compute_inundation_mask(dem, water_level):
    return dem <= water_level

def compute_building_flood_stats(buildings_gdf, building_id_raster, inundation_mask):
    """
    For each building:
      - total pixel count
      - flooded pixel count
      - percent flooded
    """
    results = []

    for b_id in range(1, len(buildings_gdf) + 1):
        building_pixels = (building_id_raster == b_id)
        total_pixels = building_pixels.sum()

        if total_pixels == 0:
            flooded_pixels = 0
        else:
            flooded_pixels = (building_pixels & inundation_mask).sum()

        flooded_pct = (flooded_pixels / total_pixels) * 100 if total_pixels > 0 else 0

        results.append({
            "building_id": b_id,
            "total_pixels": int(total_pixels),
            "flooded_pixels": int(flooded_pixels),
            "flooded_pct": float(flooded_pct)
        })

    return results

def attach_stats_to_gdf(buildings_gdf, stats):
    buildings_gdf["building_id"] = [s["building_id"] for s in stats]
    buildings_gdf["total_pixels"] = [s["total_pixels"] for s in stats]
    buildings_gdf["flooded_pixels"] = [s["flooded_pixels"] for s in stats]
    buildings_gdf["flooded_pct"] = [s["flooded_pct"] for s in stats]
    buildings_gdf["flooded"] = buildings_gdf["flooded_pixels"] > 0
    return buildings_gdf
