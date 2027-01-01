"""Modular co-occurrence network with modules placed as separate clusters (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
nodes = sorted(set(d.source) | set(d.target))
module = {n: n.split("-")[0] for n in nodes}
mods = sorted(set(module.values()))
mod_col = {m: pal[i] for i, m in enumerate(mods)}

# place each module on a circle, and modules around a larger circle
centers = {}
for i, m in enumerate(mods):
    a = np.deg2rad(90 - i * 360 / len(mods))
    centers[m] = np.array([1.55 * np.cos(a), 1.55 * np.sin(a)])
pos = {}
for m in mods:
    members = [n for n in nodes if module[n] == m]
    for j, n in enumerate(members):
        a = np.deg2rad(90 - j * 360 / len(members))
        pos[n] = centers[m] + np.array([0.62 * np.cos(a), 0.62 * np.sin(a)])

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")
for r in d.itertuples(index=False):
    x1, y1 = pos[r.source]
    x2, y2 = pos[r.target]
    if r.edge_type == "between":
        ax.plot([x1, x2], [y1, y2], color="#B0B0B0", lw=0.6, ls=(0, (2, 1.5)), zorder=1)
    else:
        ax.plot([x1, x2], [y1, y2], color=mod_col[module[r.source]], lw=0.7, alpha=0.55, zorder=1)

for n in nodes:
    x, y = pos[n]
    ax.scatter([x], [y], s=42, color=mod_col[module[n]], zorder=3, edgecolors="white", linewidths=0.4)

for m in mods:
    cx, cy = centers[m]
    ax.text(cx, cy, m, ha="center", va="center", fontsize=8, color=mod_col[m])

ax.set_axis_off()
ax.margins(0.12)
house.save_house(fig, "figure", cells=cells)
