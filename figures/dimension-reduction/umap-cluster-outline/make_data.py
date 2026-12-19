"""Simulated UMAP with six well-separated clusters. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(204)
centres = {
    "CD4 T": (-3.4, 1.2),
    "CD8 T": (-2.2, -2.8),
    "B": (2.8, 2.5),
    "NK": (-0.1, 3.3),
    "Mono": (3.6, -1.2),
    "DC": (1.4, -3.6),
}
n_per = {"CD4 T": 210, "CD8 T": 170, "B": 150, "NK": 110, "Mono": 190, "DC": 80}

rows = []
k = 1
for cl, (cx, cy) in centres.items():
    n = n_per[cl]
    xy = rng.normal([cx, cy], [0.48, 0.44], size=(n, 2))
    for i in range(n):
        rows.append((f"c{k:04d}", cl, round(float(xy[i, 0]), 4), round(float(xy[i, 1]), 4)))
        k += 1

pd.DataFrame(rows, columns=["cell", "cluster", "umap1", "umap2"]).to_csv(
    Path(__file__).resolve().parent / "data.csv", index=False
)
