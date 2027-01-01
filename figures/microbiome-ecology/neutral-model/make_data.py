"""Simulated taxon abundance and occurrence for a neutral community model. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270115)
n = 220
logp = rng.uniform(-5.2, -1.2, size=n)
p = 10 ** logp
# occurrence rises with abundance
freq = 1 / (1 + np.exp(-(logp + 3.2) * 2.4))
freq = np.clip(freq + rng.normal(0, 0.08, size=n), 0.01, 0.99)
# a few outliers
idx = rng.choice(n, size=28, replace=False)
freq[idx[:14]] = np.clip(freq[idx[:14]] + rng.uniform(0.22, 0.38, size=14), 0, 0.99)
freq[idx[14:]] = np.clip(freq[idx[14:]] - rng.uniform(0.22, 0.38, size=14), 0.01, 1)
pd.DataFrame({
    "taxon": [f"OTU{i+1}" for i in range(n)],
    "mean_abundance": p,
    "occurrence": freq,
}).to_csv(Path(__file__).with_name("data.csv"), index=False)
