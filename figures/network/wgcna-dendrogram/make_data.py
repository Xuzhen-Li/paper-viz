"""Simulated gene expression matrix for a WGCNA-style dendrogram. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270108)
n_genes = 36
n_samples = 12
# three latent modules
modules = np.array([0] * 12 + [1] * 12 + [2] * 12)
latent = rng.normal(size=(3, n_samples))
expr = np.zeros((n_genes, n_samples))
for i in range(n_genes):
    expr[i] = latent[modules[i]] + rng.normal(scale=0.45, size=n_samples)
genes = [f"Gene{i:02d}" for i in range(1, n_genes + 1)]
samples = [f"S{i:02d}" for i in range(1, n_samples + 1)]
df = pd.DataFrame(expr, columns=samples)
df.insert(0, "gene", genes)
df.to_csv(Path(__file__).with_name("data.csv"), index=False)
