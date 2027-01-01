"""Spatial transcriptomics spots drawn as cell-type composition pies (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Wedge

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")
types = ["Epithelial", "Stromal", "Immune", "Endothelial"]
cols = [pal[i] for i in range(len(types))]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")
radius = 0.38

for r in d.itertuples(index=False):
    vals = np.array([getattr(r, t) for t in types], dtype=float)
    start = 90.0
    for v, col in zip(vals, cols):
        sweep = 360.0 * v / vals.sum()
        ax.add_patch(Wedge((r.x, r.y), radius, start - sweep, start, facecolor=col, edgecolor="white", lw=0.2))
        start -= sweep

ax.set_xlim(-0.7, d.x.max() + 0.7)
ax.set_ylim(-0.7, d.y.max() + 1.5)
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("Spatial x")
ax.set_ylabel("Spatial y")
for sp in ax.spines.values():
    sp.set_visible(False)
handles = [Patch(facecolor=c, label=t) for c, t in zip(cols, types)]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=2,
          frameon=False, fontsize=6, handlelength=0.9, columnspacing=0.8)
house.save_house(fig, "figure", cells=cells)
