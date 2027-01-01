"""Simulated spatial spots with cell-type proportions. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270118)
rows = []
types = ["Epithelial", "Stromal", "Immune", "Endothelial"]
for ix in range(8):
    for iy in range(7):
        # composition shifts across the tissue
        base = np.array([
            0.15 + 0.55 * ix / 7,
            0.45 - 0.25 * ix / 7,
            0.15 + 0.35 * iy / 6,
            0.20,
        ])
        base = np.clip(base + rng.normal(0, 0.04, size=4), 0.02, None)
        base = base / base.sum()
        row = {"spot": f"s{ix}_{iy}", "x": ix, "y": iy}
        for t, v in zip(types, base):
            row[t] = round(float(v), 4)
        rows.append(row)
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
