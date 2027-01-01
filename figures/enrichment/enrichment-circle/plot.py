"""Circular enrichment plot with category, significance and up/down rings (house style).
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
onto_col = {"BP": pal[0], "MF": pal[1], "CC": pal[2]}
up_col, down_col = pal[3], pal[0]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
n = len(d)
gap = 2.0
width = (360 - gap * n) / n

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")

for i, r in enumerate(d.itertuples(index=False)):
    a0 = 90 - i * (width + gap)
    a1 = a0 - width
    ax.add_patch(Wedge((0, 0), 1.00, a1, a0, width=0.16, facecolor=onto_col[r.ontology], edgecolor="white", lw=0.4))
    frac = r.background / d.background.max()
    ax.add_patch(Wedge((0, 0), 0.82, a1, a0, width=0.16 * frac + 0.02, facecolor="#D0D0D0", edgecolor="white", lw=0.3))
    total = r.up + r.down
    up_frac = r.up / total if total else 0
    ax.add_patch(Wedge((0, 0), 0.62, a1, a0, width=0.14, facecolor=down_col, edgecolor="white", lw=0.3, alpha=0.35))
    amid = a0 - width * up_frac
    ax.add_patch(Wedge((0, 0), 0.62, amid, a0, width=0.14, facecolor=up_col, edgecolor="none"))
    amid_lab = (a0 + a1) / 2
    ang = np.deg2rad(amid_lab)
    x, y = 1.08 * np.cos(ang), 1.08 * np.sin(ang)
    deg = amid_lab % 360
    left = 90 < deg < 270
    rot = deg + 180 if left else deg
    ha = "right" if left else "left"
    ax.text(x, y, r.term, rotation=rot, rotation_mode="anchor", ha=ha, va="center", fontsize=6.5)

ax.text(0, 0.06, "Outer: ontology", ha="center", va="center", fontsize=5.5, color="#333333")
ax.text(0, -0.08, "Middle: background", ha="center", va="center", fontsize=5.5, color="#555555")
ax.text(0, -0.22, "Inner: up / down", ha="center", va="center", fontsize=5.5, color="#555555")

handles = [
    Patch(facecolor=onto_col["BP"], label="BP"),
    Patch(facecolor=onto_col["MF"], label="MF"),
    Patch(facecolor=onto_col["CC"], label="CC"),
    Patch(facecolor=up_col, label="Up"),
    Patch(facecolor=down_col, alpha=0.35, label="Down"),
]
ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.02), ncol=5,
          frameon=False, fontsize=5.5, handlelength=0.9, columnspacing=0.7)
ax.set_xlim(-1.55, 1.55)
ax.set_ylim(-1.85, 1.50)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
