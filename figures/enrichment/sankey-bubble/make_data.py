"""Simulated gene-to-pathway enrichment table. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270110)
terms = [
    ("Pathway A", 0.18, 0.002, 8),
    ("Pathway B", 0.14, 0.006, 6),
    ("Pathway C", 0.11, 0.012, 5),
    ("Pathway D", 0.09, 0.021, 4),
    ("Pathway E", 0.07, 0.040, 4),
]
genes = [f"G{i}" for i in range(1, 15)]
rows = []
for term, ratio, p, count in terms:
    members = list(rng.choice(genes, size=count, replace=False))
    for g in members:
        rows.append({"gene": g, "term": term, "ratio": ratio, "pvalue": p, "count": count})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
