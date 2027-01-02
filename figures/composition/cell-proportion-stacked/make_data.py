"""Simulated cell-type counts for six samples in two conditions. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(205)
samples = [
    ("C1", "Control"),
    ("C2", "Control"),
    ("C3", "Control"),
    ("S1", "Stimulated"),
    ("S2", "Stimulated"),
    ("S3", "Stimulated"),
]
types = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
# expected proportions
base = {
    "Control":     np.array([0.28, 0.18, 0.16, 0.10, 0.22, 0.06]),
    "Stimulated":  np.array([0.18, 0.26, 0.12, 0.16, 0.20, 0.08]),
}

rows = []
for sample, cond in samples:
    p = base[cond] + rng.normal(0, 0.015, size=len(types))
    p = np.clip(p, 0.03, None)
    p = p / p.sum()
    n = int(rng.integers(820, 980))
    counts = rng.multinomial(n, p)
    for t, c in zip(types, counts):
        rows.append((sample, cond, t, int(c)))

pd.DataFrame(rows, columns=["sample", "condition", "cell_type", "count"]).to_csv(
    Path(__file__).resolve().parent / "data.csv", index=False
)
