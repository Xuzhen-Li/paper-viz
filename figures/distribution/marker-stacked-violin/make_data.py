"""Simulated marker-gene expression across six PBMC-like clusters. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(201)
clusters = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
genes = ["IL7R", "CD8A", "MS4A1", "NKG7", "LYZ", "FCER1A", "CD3D", "GNLY"]
n_per = 90

# mean log-normalised expression: rows = genes, columns = clusters
means = {
    "IL7R":   [2.4, 1.1, 0.3, 0.4, 0.2, 0.3],
    "CD8A":   [0.3, 2.6, 0.2, 1.4, 0.2, 0.3],
    "MS4A1":  [0.2, 0.2, 2.8, 0.2, 0.2, 0.3],
    "NKG7":   [0.4, 1.8, 0.2, 2.7, 0.3, 0.3],
    "LYZ":    [0.3, 0.3, 0.3, 0.3, 2.9, 1.6],
    "FCER1A": [0.2, 0.2, 0.3, 0.2, 0.6, 2.5],
    "CD3D":   [2.5, 2.6, 0.2, 0.5, 0.2, 0.3],
    "GNLY":   [0.3, 1.5, 0.2, 2.4, 0.2, 0.2],
}

rows = []
cell_id = 1
for j, cl in enumerate(clusters):
    for _ in range(n_per):
        cell = f"c{cell_id:04d}"
        cell_id += 1
        for gene in genes:
            mu = means[gene][j]
            # dropout-like zeros plus log-normal positive mass
            if rng.random() < max(0.04, 0.55 * np.exp(-mu)):
                val = 0.0
            else:
                val = float(np.clip(rng.lognormal(np.log(max(mu, 0.15)), 0.38), 0, 4.2))
            rows.append((cell, cl, gene, round(val, 4)))

df = pd.DataFrame(rows, columns=["cell", "cluster", "gene", "expression"])
df.to_csv(Path(__file__).resolve().parent / "data.csv", index=False)
