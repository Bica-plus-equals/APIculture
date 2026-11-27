from pathlib import Path
import rasterio
import numpy as np
from rasterio.transform import xy
from pyproj import Transformer


def load_data():
    data_dir = Path("data")
    files = sorted(data_dir.glob('*.tif'))

    print(f'Found {len(files)} images')
    return files


def preprocess_ndvi(files, n_days=31):
    """
    Convert NDVI rasters into a 6-channel feature array for ConvLSTM inference.

    Channels: NDVI, sin(date), cos(date), latitude, longitude, validity mask.

    Args:
        files: Sorted list of NDVI raster paths.
        n_days: Number of days to process.

    Returns:
        np.ndarray: Float32 array of shape (T, 6, H, W).
    """

    images = []
    dates = []

    # 1. Load NDVI rasters and dates
    for file in files[:n_days]:
        with rasterio.open(file) as src:
            ndvi = src.read(1).astype("float32")

        images.append(ndvi)
        dates.append(np.datetime64(file.stem.replace("NDVI_", "")))

    images = np.stack(images)
    dates = np.array(dates)

    T, H, W = images.shape

    # 2. Generate sinusoidal date features
    day_of_year = (
        (dates - dates.astype("datetime64[Y]"))
        .astype("timedelta64[D]")
        .astype(int)
    )

    sin_date = np.sin(2 * np.pi * day_of_year / 365.25)
    cos_date = np.cos(2 * np.pi * day_of_year / 365.25)

    sin_maps = np.broadcast_to(sin_date[:, None, None], (T, H, W))
    cos_maps = np.broadcast_to(cos_date[:, None, None], (T, H, W))

    # 3. Generate latitude/longitude features
    with rasterio.open(files[0]) as src:
        rows, cols = np.indices((H, W))
        xs, ys = xy(src.transform, rows, cols)

        converter = Transformer.from_crs(
            src.crs, "EPSG:4326", always_xy=True
        )
        lon, lat = converter.transform(xs, ys)

    lat = np.asarray(lat, dtype="float32").reshape(H, W) / 90
    lon = np.asarray(lon, dtype="float32").reshape(H, W) / 180

    lat_maps = np.broadcast_to(lat, (T, H, W))
    lon_maps = np.broadcast_to(lon, (T, H, W))

    # 4. Create validity mask and replace NaNs
    valid = np.isfinite(images[0]).astype("float32")

    np.nan_to_num(images, copy=False, nan=0.0)

    valid_maps = np.broadcast_to(valid, (T, H, W))

    # 5. Combine all six channels
    features = np.stack([
        images,
        sin_maps,
        cos_maps,
        lat_maps,
        lon_maps,
        valid_maps
    ], axis=1).astype("float32")

    print(f"Preprocessed features: {features.shape}")

    return features, dates, valid



