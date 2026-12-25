"""Simulated cell-type proportions across time, with replicate samples. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(208)
times = [0, 3, 7, 14, 21]
types = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
# mean proportion trajectories (rows = time, columns = types)
means = np.array([
    [0.30, 0.16, 0.18, 0.08, 0.22, 0.06],
    [0.26, 0.18, 0.16, 0.10, 0.23, 0.07],
    [0.20, 0.24, 0.14, 0.14, 0.21, 0.07],
    [0.18, 0.28, 0.12, 0.16, 0.18, 0.08],
    [0.17, 0.30, 0.11, 0.15, 0.18, 0.09],
])
n_rep = 4

rows = []
for i, t in enumerate(times):
    for r in range(1, n_rep + 1):
        p = means[i] + rng.normal(0, 0.012, size=len(types))
        p = np.clip(p, 0.02, None)
        p = p / p.sum()
        for typ, val in zip(types, p):
            rows.append((t, f"R{r}", typ, round(float(val), 4)))

pd.DataFrame(rows, columns=["day", "replicate", "cell_type", "proportion"]).to_csv(
    Path(__file__).resolve().parent / "data.csv", index=False
)
