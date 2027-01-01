"""Simulated rank-abundance tables for three communities. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270117)
rows = []
shapes = {"Community A": 0.55, "Community B": 0.95, "Community C": 1.45}
for name, slope in shapes.items():
    ranks = np.arange(1, 41)
    abund = ranks.astype(float) ** (-slope)
    abund = abund * rng.lognormal(0, 0.05, size=len(ranks))
    abund = abund / abund.sum()
    for rk, ab in zip(ranks, abund):
        rows.append({"community": name, "rank": int(rk), "relative_abundance": float(ab)})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
