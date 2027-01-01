"""Simulated bipartite edges between samples and taxa. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270105)
samples = [f"Sample {i}" for i in range(1, 7)]
taxa = [f"Taxon {c}" for c in "ABCDEFGH"]
rows = []
for s_i, s in enumerate(samples):
    for t_i, t in enumerate(taxa):
        # shared core taxa plus some sample-specific links
        p = 0.72 if t_i < 3 else 0.28
        if rng.random() < p:
            rows.append({"sample": s, "taxon": t, "weight": round(float(rng.uniform(0.2, 1.0)), 3)})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
