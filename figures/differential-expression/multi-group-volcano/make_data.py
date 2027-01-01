"""Simulated multi-comparison differential results. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270112)
comps = ["A vs Ctrl", "B vs Ctrl", "C vs Ctrl", "D vs Ctrl"]
rows = []
for c in comps:
    for i in range(180):
        lfc = float(rng.normal(0, 1.15))
        p = float(10 ** (-abs(lfc) * rng.uniform(0.4, 2.2)))
        rows.append({"comparison": c, "gene": f"g{i+1}", "log2fc": round(lfc, 3), "pvalue": p})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
