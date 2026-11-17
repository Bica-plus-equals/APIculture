
import numpy as np
from scipy import ndimage

def find_hotspots(ndvi, valid_mask, top_n=5):
    valid = valid_mask.astype(bool) & np.isfinite(ndvi)

    threshold = np.percentile(ndvi[valid], 90)
    high_ndvi = valid & (ndvi >= threshold)

    # Group neighbouring high-NDVI pixels
    labels, n_regions = ndimage.label(high_ndvi)

    hotspots = []

    for region_id in range(1, n_regions + 1):
        pixels = labels == region_id
        area = pixels.sum()

        rows, cols = np.where(pixels)

        hotspots.append({
            "region_id": region_id,
            "mean_ndvi": float(ndvi[pixels].mean()),
            "area_pixels": int(area),
            "row": float(rows.mean()),
            "col": float(cols.mean())
        })

    hotspots.sort(
        key=lambda h: h["mean_ndvi"],
        reverse=True
    )

    return hotspots[:top_n]

