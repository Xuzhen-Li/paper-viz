"""Simulated ligand-receptor communication scores. Fixed seed."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(206)
pairs = [
    "CCL5-CCR5",
    "CXCL10-CXCR3",
    "IL7-IL7R",
    "TNF-TNFRSF1A",
    "IFNG-IFNGR1",
    "TGFB1-TGFBR2",
    "CD40LG-CD40",
    "HLA-DRA-CD4",
]
routes = [
    "Mono>CD4 T",
    "Mono>CD8 T",
    "DC>CD4 T",
    "DC>CD8 T",
    "NK>Mono",
    "CD8 T>Mono",
    "B>CD4 T",
    "CD4 T>B",
]
# stronger routes for a few pairs
boost = {
    ("CCL5-CCR5", "CD8 T>Mono"): 2.4,
    ("CCL5-CCR5", "NK>Mono"): 2.1,
    ("CXCL10-CXCR3", "Mono>CD8 T"): 2.6,
    ("CXCL10-CXCR3", "DC>CD8 T"): 2.2,
    ("IL7-IL7R", "DC>CD4 T"): 2.0,
    ("TNF-TNFRSF1A", "Mono>CD4 T"): 1.8,
    ("IFNG-IFNGR1", "NK>Mono"): 2.3,
    ("IFNG-IFNGR1", "CD8 T>Mono"): 2.5,
    ("TGFB1-TGFBR2", "Mono>CD4 T"): 1.6,
    ("CD40LG-CD40", "CD4 T>B"): 2.7,
    ("HLA-DRA-CD4", "DC>CD4 T"): 2.4,
    ("HLA-DRA-CD4", "Mono>CD4 T"): 1.9,
}

rows = []
for pair in pairs:
    for route in routes:
        strength = float(np.clip(rng.lognormal(-0.55, 0.40), 0.05, 3.2))
        strength *= boost.get((pair, route), 0.55)
        strength = float(np.clip(strength, 0.04, 3.4))
        # smaller p when strength is high
        p = float(np.clip(np.exp(-2.1 * strength) * rng.uniform(0.35, 1.1), 1e-4, 0.8))
        rows.append((pair, route, round(strength, 4), round(p, 6)))

pd.DataFrame(rows, columns=["pair", "route", "strength", "pvalue"]).to_csv(
    Path(__file__).resolve().parent / "data.csv", index=False
)
