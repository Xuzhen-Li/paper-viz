"""Simulated cell-cell communication edges and node sizes. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(207)
nodes = [
    ("CD4 T", 210),
    ("CD8 T", 170),
    ("B", 150),
    ("NK", 110),
    ("Mono", 190),
    ("DC", 80),
]
# directed communication strengths (sender, receiver, weight)
raw = [
    ("DC", "CD4 T", 2.6),
    ("DC", "CD8 T", 2.1),
    ("Mono", "CD4 T", 1.8),
    ("Mono", "CD8 T", 1.5),
    ("Mono", "NK", 1.2),
    ("CD8 T", "Mono", 2.3),
    ("NK", "Mono", 2.0),
    ("CD4 T", "B", 1.7),
    ("B", "CD4 T", 1.1),
    ("CD4 T", "CD8 T", 0.9),
    ("NK", "CD8 T", 0.8),
    ("DC", "B", 1.0),
    ("Mono", "B", 0.7),
    ("CD8 T", "DC", 0.6),
]

node_df = pd.DataFrame(nodes, columns=["node", "n_cells"])
edge_rows = []
for s, t, w in raw:
    w = float(np.clip(w + rng.normal(0, 0.06), 0.4, 3.0))
    edge_rows.append((s, t, round(w, 4)))
edge_df = pd.DataFrame(edge_rows, columns=["source", "target", "weight"])

out = Path(__file__).resolve().parent
node_df.to_csv(out / "data_nodes.csv", index=False)
edge_df.to_csv(out / "data.csv", index=False)
