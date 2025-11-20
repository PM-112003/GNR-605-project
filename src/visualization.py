import os
import numpy as np
import matplotlib.pyplot as plt
import imageio

def render_frame(frame_path, dem, inundation_mask, building_id_raster):
    plt.figure(figsize=(6,6))

    # DEM background
    plt.imshow(dem, cmap="terrain")

    # Water overlay
    plt.imshow(np.ma.masked_where(~inundation_mask, inundation_mask),
               cmap="Blues", alpha=0.4)

    # Highlight flooded buildings
    flooded_buildings = np.unique(building_id_raster[inundation_mask])
    for b_id in flooded_buildings:
        if b_id == 0:
            continue
        mask = (building_id_raster == b_id)
        ys, xs = np.where(mask)
        plt.scatter(xs, ys, s=1, color="red")

    plt.axis("off")
    plt.savefig(frame_path, bbox_inches="tight", dpi=130)
    plt.close()

def create_mp4(output_path, frames_dir, fps=4):
    frames = sorted([frames_dir + "/" + f for f in os.listdir(frames_dir) if f.endswith(".png")])
    images = [imageio.imread(f) for f in frames]
    imageio.mimsave(output_path, images, fps=fps)
