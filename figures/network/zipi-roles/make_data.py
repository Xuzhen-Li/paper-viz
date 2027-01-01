"""Simulated Zi-Pi node roles. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270107)
rows = []
for i in range(1, 81):
    zi = float(rng.normal(0.2, 1.15))
    pi = float(np.clip(rng.beta(1.4, 3.2), 0, 0.95))
    rows.append({"node": f"OTU{i:02d}", "zi": round(zi, 3), "pi": round(pi, 3)})
# a few hubs
rows += [
    {"node": "OTU81", "zi": 3.1, "pi": 0.22},
    {"node": "OTU82", "zi": 2.8, "pi": 0.71},
    {"node": "OTU83", "zi": 1.1, "pi": 0.74},
    {"node": "OTU84", "zi": 3.4, "pi": 0.18},
]
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
