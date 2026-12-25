"""Simulated UMAP with four marker-gene expression columns. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(202)
centres = {
    "CD4 T": (-3.2, 1.6),
    "CD8 T": (-1.4, -2.4),
    "B": (2.8, 2.2),
    "NK": (0.4, 3.4),
    "Mono": (3.6, -1.8),
    "DC": (1.2, -3.6),
}
n_per = {"CD4 T": 220, "CD8 T": 180, "B": 160, "NK": 120, "Mono": 200, "DC": 90}
# gene mean by cluster
gene_mu = {
    "CD3D":  {"CD4 T": 2.3, "CD8 T": 2.4, "B": 0.15, "NK": 0.35, "Mono": 0.12, "DC": 0.18},
    "CD8A":  {"CD4 T": 0.25, "CD8 T": 2.5, "B": 0.12, "NK": 1.3, "Mono": 0.12, "DC": 0.15},
    "MS4A1": {"CD4 T": 0.12, "CD8 T": 0.12, "B": 2.6, "NK": 0.12, "Mono": 0.12, "DC": 0.18},
    "LYZ":   {"CD4 T": 0.18, "CD8 T": 0.18, "B": 0.20, "NK": 0.22, "Mono": 2.7, "DC": 1.5},
}

rows = []
k = 1
for cl, (cx, cy) in centres.items():
    n = n_per[cl]
    xy = rng.normal([cx, cy], [0.55, 0.50], size=(n, 2))
    for i in range(n):
        rec = {"cell": f"c{k:04d}", "cluster": cl, "umap1": round(float(xy[i, 0]), 4),
               "umap2": round(float(xy[i, 1]), 4)}
        k += 1
        for gene, mu_map in gene_mu.items():
            mu = mu_map[cl]
            if rng.random() < max(0.05, 0.50 * np.exp(-mu)):
                val = 0.0
            else:
                val = float(np.clip(rng.lognormal(np.log(max(mu, 0.12)), 0.35), 0, 4.0))
            rec[gene] = round(val, 4)
        rows.append(rec)

pd.DataFrame(rows).to_csv(Path(__file__).resolve().parent / "data.csv", index=False)
