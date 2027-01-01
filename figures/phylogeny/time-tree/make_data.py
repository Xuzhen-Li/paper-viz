"""Simulated time-calibrated tree. Ages are million years before present. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270103)
tips = [f"Sp. {c}" for c in "abcdefghijkl"]
# hand-set divergence ages so the time axis is interpretable
# tree as parent links; node_age is age of the node
nodes = {}

def add(node, parent, age, tip):
    nodes[node] = {"parent": parent, "age": age, "tip": tip}

add("root", "", 120.0, 0)
add("n1", "root", 78.0, 0)
add("n2", "root", 96.0, 0)
add("n3", "n1", 42.0, 0)
add("n4", "n1", 28.0, 0)
add("n5", "n2", 64.0, 0)
add("n6", "n2", 36.0, 0)
add("n7", "n3", 18.0, 0)
add("n8", "n5", 31.0, 0)
add("n9", "n6", 15.0, 0)
for t, p in [
    ("Sp. a", "n7"), ("Sp. b", "n7"),
    ("Sp. c", "n3"),
    ("Sp. d", "n4"), ("Sp. e", "n4"),
    ("Sp. f", "n8"), ("Sp. g", "n8"),
    ("Sp. h", "n5"),
    ("Sp. i", "n9"), ("Sp. j", "n9"),
    ("Sp. k", "n6"),
    ("Sp. l", "n2"),
]:
    add(t, p, 0.0, 1)

rows = []
for node, info in nodes.items():
    rows.append({
        "node": node,
        "parent": info["parent"],
        "age_mya": info["age"],
        "is_tip": info["tip"],
        "tip_label": node if info["tip"] else "",
    })
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
