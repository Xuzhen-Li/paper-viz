"""Simulated competing-risk follow-up. Fixed seed.
status: 0 censored, 1 event of interest, 2 competing event."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270121)
rows = []
for group, rate1, rate2 in [("Treatment", 0.045, 0.025), ("Control", 0.075, 0.030)]:
    for i in range(120):
        t1 = rng.exponential(1 / rate1)
        t2 = rng.exponential(1 / rate2)
        tc = rng.uniform(6, 36)
        t = min(t1, t2, tc)
        if t == tc:
            status = 0
        elif t1 < t2:
            status = 1
        else:
            status = 2
        rows.append({"group": group, "time": round(float(t), 3), "status": status})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
