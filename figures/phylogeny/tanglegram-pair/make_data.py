"""Simulated tip-labelled trees for a tanglegram. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270101)
tips = [f"S{i:02d}" for i in range(1, 13)]

def random_tree(order, prefix):
    # Build a binary tree by successive joins; record parent links and branch lengths.
    nodes = {t: {"parent": None, "length": 0.0, "tip": True} for t in order}
    active = list(order)
    k = 0
    while len(active) > 1:
        i = int(rng.integers(0, len(active) - 1))
        a, b = active[i], active[i + 1]
        k += 1
        name = f"{prefix}{k}"
        nodes[name] = {"parent": None, "length": float(rng.uniform(0.4, 1.2)), "tip": False}
        nodes[a]["parent"] = name
        nodes[b]["parent"] = name
        if nodes[a]["length"] == 0:
            nodes[a]["length"] = float(rng.uniform(0.3, 1.0))
        if nodes[b]["length"] == 0:
            nodes[b]["length"] = float(rng.uniform(0.3, 1.0))
        active = active[:i] + [name] + active[i + 2:]
    root = active[0]
    nodes[root]["length"] = 0.0
    return nodes, root

left_order = tips[:]
right_order = tips[:]
rng.shuffle(right_order)
# keep some shared structure by sorting a subset
left, lroot = random_tree(left_order, "L")
right, rroot = random_tree(right_order, "R")

rows = []
for side, nodes in (("left", left), ("right", right)):
    for node, info in nodes.items():
        rows.append({
            "tree": side,
            "node": node,
            "parent": info["parent"] or "",
            "branch_length": round(info["length"], 3),
            "is_tip": int(info["tip"]),
            "tip_label": node if info["tip"] else "",
        })
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
