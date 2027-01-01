"""Simulated individual follow-up records for a swimmer plot. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270120)
rows = []
events = []
for i in range(16):
    pid = f"P{i+1:02d}"
    duration = float(rng.uniform(4, 24))
    response = rng.choice(["PR", "SD", "PD"], p=[0.45, 0.35, 0.20])
    end = rng.choice(["Ongoing", "Progression", "Death"], p=[0.45, 0.35, 0.20])
    rows.append({"patient": pid, "duration": round(duration, 2), "response": response, "end": end})
    n_ev = int(rng.integers(0, 3))
    for _ in range(n_ev):
        t = float(rng.uniform(1, duration * 0.9))
        kind = rng.choice(["Response", "Adverse event"])
        events.append({"patient": pid, "time": round(t, 2), "event": kind})
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
pd.DataFrame(events).to_csv(Path(__file__).with_name("events.csv"), index=False)
