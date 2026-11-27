import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from preprocess import preprocess_ndvi, load_data

class NDVIDataset(Dataset):
    def __init__(self, features, dates, valid, window=30):
        # Shares memory with NumPy instead of copying
        self.features = torch.from_numpy(features)
        self.window = window
        self.valid = torch.from_numpy(valid)

        # Only use consecutive calendar days
        self.starts = [
            i for i in range(len(dates) - window)
            if np.all(np.diff(dates[i:i + window + 1])
                      == np.timedelta64(1, "D"))
        ]

    def __len__(self):
        return len(self.starts)

    def __getitem__(self, index):
        i = self.starts[index]

        X = self.features[i:i + self.window]
        y = self.features[i + self.window, 0:1]

        mask = self.valid[None]

        return X, y, mask

#### --- Load files
files = load_data()

#### --- Create feature tensor shape (31, 6, 231, 369)
features, dates, valid = preprocess_ndvi(files)

#### --- Create DataLoader
dataset = NDVIDataset(features, dates, valid, window=31)

loader = DataLoader(
    dataset,
    batch_size=1,     # Reduced from 8
    shuffle=False,
    num_workers=0
)

X, y, mask = next(iter(loader))

print(X.shape)
print(y.shape)
print(mask.shape)