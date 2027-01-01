"""Simulated modular microbial co-occurrence edges. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270106)
modules = {"M1": 7, "M2": 6, "M3": 6}
nodes = []
for m, n in modules.items():
    for i in range(1, n + 1):
        nodes.append((f"{m}-{i}", m))
rows = []
by = {}
for name, m in nodes:
    by.setdefault(m, []).append(name)
for m, members in by.items():
    for i, a in enumerate(members):
        for b in members[i + 1:]:
            if rng.random() < 0.45:
                rows.append({"source": a, "target": b, "weight": round(float(rng.uniform(0.3, 1)), 3), "edge_type": "within"})
# a few between-module edges
pairs = [("M1", "M2"), ("M2", "M3"), ("M1", "M3")]
for a, b in pairs:
    for _ in range(2):
        rows.append({
            "source": by[a][int(rng.integers(0, len(by[a])))],
            "target": by[b][int(rng.integers(0, len(by[b])))],
            "weight": round(float(rng.uniform(0.2, 0.6)), 3),
            "edge_type": "between",
        })
pd.DataFrame(rows).drop_duplicates(["source", "target"]).to_csv(Path(__file__).with_name("data.csv"), index=False)
