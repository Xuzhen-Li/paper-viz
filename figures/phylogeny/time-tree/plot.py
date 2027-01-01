"""Time-calibrated phylogeny coloured by divergence time (house style). Simulated data.
x axis runs from the root age to the present. Branch colour follows the age of the child node.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"
periods = [
    (145.0, 66.0, "Cretaceous"),
    (66.0, 23.0, "Paleogene"),
    (23.0, 2.6, "Neogene"),
    (2.6, 0.0, "Q"),
]

house.apply_house_style()
cmap = house.house_cmap("house_warm")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
parent, age, children, tip = {}, {}, {}, {}
for r in d.itertuples(index=False):
    parent[r.node] = r.parent if isinstance(r.parent, str) and r.parent else None
    age[r.node] = float(r.age_mya)
    tip[r.node] = bool(int(r.is_tip))
    children.setdefault(r.node, [])
for node, par in parent.items():
    if par:
        children.setdefault(par, []).append(node)
root = [n for n, p in parent.items() if p is None][0]

order = []
y = {}
def place(n):
    kids = children.get(n, [])
    if not kids:
        y[n] = float(len(order))
        order.append(n)
        return y[n]
    ys = [place(c) for c in kids]
    y[n] = float(np.mean(ys))
    return y[n]
place(root)

fig, ax = house.house_figure(cells=cells)
root_age = age[root]
# geological bands
band_cols = ["#F4F1EA", "#E7EEF4", "#F7F1E4", "#EEEEEE"]
for (old, young, name), col in zip(periods, band_cols):
    left = max(young, 0.0)
    right = min(old, root_age + 4)
    if right <= left:
        continue
    ax.axvspan(left, right, color=col, zorder=0)
    mid = (left + right) / 2
    if name != "Q":
        ax.text(mid, len(order) - 0.15, name, ha="center", va="bottom", fontsize=6.5, color="#555555")

norm = Normalize(vmin=0.0, vmax=root_age)
segs, cols = [], []
def draw(n):
    for c in children.get(n, []):
        # horizontal branch from parent age to child age, at child y
        segs.append([(age[n], y[c]), (age[c], y[c])])
        cols.append(cmap(norm((age[n] + age[c]) / 2)))
        draw(c)
    kids = children.get(n, [])
    if kids:
        ys = [y[c] for c in kids]
        segs.append([(age[n], min(ys)), (age[n], max(ys))])
        cols.append(cmap(norm(age[n])))
draw(root)
ax.add_collection(LineCollection(segs, colors=cols, linewidths=1.6, zorder=2))

for t in order:
    ax.plot(age[t], y[t], "o", ms=3.2, color=cmap(norm(0.0)), markeredgecolor="none", zorder=3)
    ax.text(-2.2, y[t], t, ha="right", va="center", fontsize=7, style="italic")

ax.set_xlim(root_age + 6, -16)
ax.set_ylim(-0.7, len(order) + 0.55)
ax.set_xlabel("Million years ago")
ax.set_yticks([])
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
house.save_house(fig, "figure", cells=cells)
