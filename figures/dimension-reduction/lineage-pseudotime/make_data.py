"""Simulated lineage pseudotime expression. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270119)
rows = []
for lineage, peak, amp in [("Lineage 1", 0.72, 1.6), ("Lineage 2", 0.38, 1.1)]:
    pt = np.sort(rng.uniform(0, 1, size=90))
    mu = amp * np.exp(-((pt - peak) ** 2) / (2 * 0.16 ** 2))
    if lineage == "Lineage 2":
        mu = 0.3 + amp * pt
    expr = mu + rng.normal(0, 0.18, size=len(pt))
    for p, e in zip(pt, expr):
        rows.append({"lineage": lineage, "pseudotime": round(float(p), 4), "expression": round(float(e), 4)})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
