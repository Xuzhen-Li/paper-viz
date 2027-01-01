"""Simulated time-course expression with cluster membership. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270113)
times = [0, 1, 2, 3, 4]
patterns = {
    "Cluster 1": np.array([0.0, 0.4, 0.9, 1.3, 1.6]),
    "Cluster 2": np.array([1.4, 0.8, 0.2, -0.3, -0.7]),
    "Cluster 3": np.array([0.1, 1.1, 0.3, -0.6, 0.0]),
}
rows = []
k = 1
for cl, base in patterns.items():
    for _ in range(10):
        noise = rng.normal(0, 0.18, size=len(times))
        for t, v in zip(times, base + noise):
            rows.append({"gene": f"Gene{k:02d}", "cluster": cl, "time": t, "expression": round(float(v), 3)})
        k += 1
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
