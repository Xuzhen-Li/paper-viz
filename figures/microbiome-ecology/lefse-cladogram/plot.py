"""LEfSe-style taxonomic cladogram coloured by enriched group (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Patch

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")
group_col = {"A": pal[0], "B": pal[3], "": "#BDBDBD"}

d = pd.read_csv(Path(__file__).with_name("data.csv"), keep_default_na=False)
children = {t: d.loc[d.parent == t, "taxon"].tolist() for t in d.taxon}
root = d.loc[d.parent == "", "taxon"].iloc[0]
info = d.set_index("taxon")

leaves = []

def collect(n):
    if not children[n]:
        leaves.append(n)
        return
    for c in children[n]:
        collect(c)

collect(root)
# angles: leave a gap at the top for the legend
gap = np.deg2rad(50)
span = 2 * np.pi - gap
angles = {}
for i, leaf in enumerate(leaves):
    angles[leaf] = np.pi / 2 + gap / 2 + (i + 0.5) * span / len(leaves)

radius = {"kingdom": 0.0, "phylum": 0.28, "class": 0.52, "order": 0.76, "genus": 1.00}

def set_angle(n):
    if n in angles:
        return angles[n]
    vals = [set_angle(c) for c in children[n]]
    angles[n] = float(np.mean(vals))
    return angles[n]

set_angle(root)

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")

def xy(n):
    r = radius[info.loc[n, "rank"]]
    a = angles[n]
    return r * np.cos(a), r * np.sin(a)

for n in d.taxon:
    if n == root:
        continue
    p = info.loc[n, "parent"]
    x0, y0 = xy(p)
    x1, y1 = xy(n)
    # radial then arc-like: draw parent radius to child angle, then radial out
    rp = radius[info.loc[p, "rank"]]
    rc = radius[info.loc[n, "rank"]]
    ap, ac = angles[p], angles[n]
    # arc at parent radius from parent angle to child angle
    if abs(ac - ap) > 1e-6:
        ts = np.linspace(ap, ac, 24)
        ax.plot(rp * np.cos(ts), rp * np.sin(ts), color="#888888", lw=0.6, zorder=1)
    ax.plot([rp * np.cos(ac), rc * np.cos(ac)], [rp * np.sin(ac), rc * np.sin(ac)],
            color="#888888", lw=0.6, zorder=1)

for n in d.taxon:
    x, y = xy(n)
    g = info.loc[n, "enriched"]
    size = 28 if g else 12
    ax.scatter([x], [y], s=size, color=group_col[g], edgecolors="#333333", linewidths=0.3, zorder=3)
    if info.loc[n, "rank"] == "genus":
        a = angles[n]
        deg = np.rad2deg(a) % 360
        left = 90 < deg < 270
        rot = deg + 180 if left else deg
        ha = "right" if left else "left"
        ax.text(1.08 * np.cos(a), 1.08 * np.sin(a), n, rotation=rot, rotation_mode="anchor",
                ha=ha, va="center", fontsize=6)

ax.scatter([0], [0], s=16, color="#BDBDBD", edgecolors="#333333", linewidths=0.3, zorder=3)
handles = [
    Patch(facecolor=group_col["A"], edgecolor="#333333", label="Enriched in A"),
    Patch(facecolor=group_col["B"], edgecolor="#333333", label="Enriched in B"),
    Patch(facecolor=group_col[""], edgecolor="#333333", label="Not differential"),
]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02), frameon=False,
          fontsize=6, ncol=1, handlelength=0.9)
ax.set_xlim(-1.55, 1.55)
ax.set_ylim(-1.45, 1.70)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
