"""Simulated gene-term enrichment links. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270109)
terms = ["Term A", "Term B", "Term C", "Term D", "Term E"]
genes = [f"Gene{i}" for i in range(1, 13)]
rows = []
for g in genes:
    lfc = float(rng.normal(0, 1.3))
    chosen = list(rng.choice(terms, size=int(rng.integers(1, 3)), replace=False))
    for t in chosen:
        rows.append({"gene": g, "term": t, "log2fc": round(lfc, 3)})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
