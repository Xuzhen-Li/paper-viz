"""Simulated local ancestry segments along one chromosome. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270123)
rows = []
ancestries = ["Ancestry 1", "Ancestry 2", "Ancestry 3"]
for i in range(12):
    pos = 0.0
    end = 100.0
    state = int(rng.integers(0, 3))
    while pos < end:
        length = float(rng.uniform(4, 22))
        stop = min(end, pos + length)
        rows.append({
            "individual": f"Ind{i+1:02d}",
            "start_mb": round(pos, 2),
            "end_mb": round(stop, 2),
            "ancestry": ancestries[state],
        })
        pos = stop
        state = int(rng.choice([s for s in range(3) if s != state]))
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
