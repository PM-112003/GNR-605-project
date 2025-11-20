# import rasterio
# import geopandas as gpd
# from shapely.geometry import box
# from raster_utils import rasterize_buildings

# dem_path = r"D:/GNR605 course project/data/dem/output_SRTMGL1.tif"
# b_clip   = r"D:/GNR605 course project/data/buildings/buildings_clipped.geojson"

# mask = rasterize_buildings(dem_path, b_clip)

# print("Building mask shape:", mask.shape)
# print("Number of building pixels:", mask.sum())


import os
import geopandas as gpd
from config import *
from raster_utils import load_dem, rasterize_building_ids
from flood_model import compute_water_levels, compute_inundation_mask, compute_building_flood_stats, attach_stats_to_gdf
from visualization import render_frame, create_mp4

# Create output folders
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

print("Loading DEM...")
dem, transform, crs, dem_shape = load_dem(DEM_PATH)

print("Loading buildings...")
buildings = gpd.read_file(BUILDINGS_PATH)

print("Rasterizing building IDs...")
building_id_raster = rasterize_building_ids(buildings, dem_shape, transform)

print("Computing water levels...")
levels = compute_water_levels(dem, N_WATER_LEVELS)

print("Rendering frames...")
for i, wl in enumerate(levels):
    inundation = compute_inundation_mask(dem, wl)
    frame_path = f"{FRAMES_DIR}/frame_{i:03d}.png"
    render_frame(frame_path, dem, inundation, building_id_raster)
    print(f"Rendered frame {i+1}/{len(levels)}")

print("Generating building-level flood stats...")
final_inundation = compute_inundation_mask(dem, levels[-1])
stats = compute_building_flood_stats(buildings, building_id_raster, final_inundation)
buildings_with_stats = attach_stats_to_gdf(buildings, stats)

output_geojson = RESULTS_DIR + "/flooded_buildings.geojson"
buildings_with_stats.to_file(output_geojson, driver="GeoJSON")
print("Saved:", output_geojson)

print("Creating MP4 animation...")
mp4_path = RESULTS_DIR + "/flood_rise.mp4"
create_mp4(mp4_path, FRAMES_DIR)

print("\nDone!")
print("MP4 saved at:", mp4_path)
print("Building stats saved at:", output_geojson)





