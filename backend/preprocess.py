### Load Data
from pathlib import Path
import rasterio


data_dir = Path("/data")
files = sorted(data_dir.glob('*.tif'))

print(f'Found {len(files)} images')
print(files[:3])