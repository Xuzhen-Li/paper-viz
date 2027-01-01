"""Simulated circular phylogeny with one discrete tip trait. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270102)
n = 24
tips = [f"T{i:02d}" for i in range(1, n + 1)]
groups = ["Clade A", "Clade B", "Clade C"]
# assign contiguous clades
trait = (["Habitat 1"] * 8) + (["Habitat 2"] * 8) + (["Habitat 3"] * 8)

nodes = {t: {"parent": "", "length": 0.0, "tip": 1} for t in tips}
# balanced-ish tree within clades then join clades
def join_group(members, prefix, start):
    active = list(members)
    k = start
    while len(active) > 1:
        a = active.pop(0)
        b = active.pop(0)
        k += 1
        name = f"{prefix}{k}"
        nodes[name] = {"parent": "", "length": float(rng.uniform(0.3, 0.8)), "tip": 0}
        nodes[a]["parent"] = name
        nodes[b]["parent"] = name
        nodes[a]["length"] = float(rng.uniform(0.25, 0.9))
        nodes[b]["length"] = float(rng.uniform(0.25, 0.9))
        active.append(name)
    return active[0], k

roots = []
k = 0
for i, g in enumerate(groups):
    members = tips[i * 8:(i + 1) * 8]
    r, k = join_group(members, "N", k)
    roots.append(r)
# join clade roots
a, b, c = roots
nodes["N90"] = {"parent": "", "length": 0.6, "tip": 0}
nodes[a]["parent"] = "N90"
nodes[b]["parent"] = "N90"
nodes["root"] = {"parent": "", "length": 0.0, "tip": 0}
nodes["N90"]["parent"] = "root"
nodes[c]["parent"] = "root"

rows = []
trait_of = dict(zip(tips, trait))
clade_of = {}
for i, g in enumerate(groups):
    for t in tips[i * 8:(i + 1) * 8]:
        clade_of[t] = g
for node, info in nodes.items():
    rows.append({
        "node": node,
        "parent": info["parent"],
        "branch_length": round(float(info["length"]), 3),
        "is_tip": info["tip"],
        "tip_label": node if info["tip"] else "",
        "clade": clade_of.get(node, ""),
        "trait": trait_of.get(node, ""),
    })
pd.DataFrame(rows).to_csv(Path(__file__).with_name("data.csv"), index=False)
