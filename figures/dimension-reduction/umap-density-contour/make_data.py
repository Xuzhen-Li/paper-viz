"""Simulated UMAP for two conditions, used for 2-D density contours. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(203)
# Control: compact lymphoid island plus a monocyte island.
# Stimulated: same islands, monocyte island shifted and tighter.
specs = {
    "Control": [
        ((-2.2, 0.6), (0.70, 0.62), 420),
        ((2.4, -1.1), (0.58, 0.52), 260),
        ((0.2, 2.6), (0.48, 0.42), 140),
    ],
    "Stimulated": [
        ((-2.0, 0.4), (0.62, 0.55), 300),
        ((2.8, -0.4), (0.50, 0.46), 380),
        ((0.6, 2.8), (0.42, 0.38), 160),
    ],
}

rows = []
k = 1
for cond, blobs in specs.items():
    for (cx, cy), (sx, sy), n in blobs:
        xy = rng.normal([cx, cy], [sx, sy], size=(n, 2))
        for i in range(n):
            rows.append((f"c{k:04d}", cond, round(float(xy[i, 0]), 4), round(float(xy[i, 1]), 4)))
            k += 1

pd.DataFrame(rows, columns=["cell", "condition", "umap1", "umap2"]).to_csv(
    Path(__file__).resolve().parent / "data.csv", index=False
)
