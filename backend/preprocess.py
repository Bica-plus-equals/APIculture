from pathlib import Path
import rasterio
import numpy as np
from rasterio.transform import xy
from pyproj import Transformer

### ---- Load Data
def load_data():
    data_dir = Path("data")
    files = sorted(data_dir.glob('*.tif'))

    # print(f'Found {len(files)} images')
    # print(files[:3])
    return files

files = load_data()

### ---- Preprocess NDVI
def preprocess_ndvi(files):
    images = []
    dates = []

    for file in files[0:31]:
        with rasterio.open(file) as src:
            ndvi = src.read(1).astype("float32")

        images.append(ndvi)
        dates.append(np.datetime64(file.stem.replace("NDVI_", "")))

    images = np.stack(images)
    dates = np.array(dates)

    #print(images.shape) 
    return images, dates

images, dates = preprocess_ndvi(files)

### ---- Add sinusoidal date features
def add_sincos_features(images, dates):
    day_of_year = (
        (dates - dates.astype("datetime64[Y]"))
        .astype("timedelta64[D]")
        .astype(int)
    )

    sin_date = np.sin(2 * np.pi * day_of_year / 365.25)
    cos_date = np.cos(2 * np.pi * day_of_year / 365.25)

    H, W = images.shape[1:]

    # Extend date features across every pixel
    sin_maps = np.broadcast_to(sin_date[:, None, None], images.shape)
    cos_maps = np.broadcast_to(cos_date[:, None, None], images.shape)

    # Three channels: NDVI, sine date, cosine date
    features = np.stack([images, sin_maps, cos_maps], axis=1)

    #print(features.shape)
    # (days, 3, H, W)
    return features

features = add_sincos_features(images, dates)

#### --- Add lat/lon features
def add_latlon_features(images, features):
    H, W = images.shape[1:]

    # Extract coordinates from the first raster
    with rasterio.open(files[0]) as src:
        rows, cols = np.indices((H, W))
        xs, ys = xy(src.transform, rows, cols)

        # Convert raster coordinates to latitude/longitude
        converter = Transformer.from_crs(
            src.crs, "EPSG:4326", always_xy=True
        )
        lon, lat = converter.transform(xs, ys)

    # Reshape and normalize coordinates
    lat = np.asarray(lat, dtype="float32").reshape(H, W) / 90
    lon = np.asarray(lon, dtype="float32").reshape(H, W) / 180

    # Expand across all dates
    lat_maps = np.broadcast_to(lat, images.shape)
    lon_maps = np.broadcast_to(lon, images.shape)

    # Add latitude and longitude to existing features
    features = np.concatenate([
        features,
        lat_maps[:, None],
        lon_maps[:, None]
    ], axis=1)

    print(features.shape)
    # (1240, 5, 231, 369)
    return features

features = add_latlon_features(images,features)