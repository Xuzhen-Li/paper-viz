"""Haplotype network with population pies and mutation ticks (house style).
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
pops = ["PopA", "PopB", "PopC"]
cols = [pal[0], pal[1], pal[3]]

haps = pd.read_csv(Path(__file__).with_name("data.csv"))
edges = pd.read_csv(Path(__file__).with_name("edges.csv"))
haps["n"] = haps[pops].sum(axis=1)

# fixed layout chosen so labels do not collide
pos = {
    "H1": (0.0, 0.0),
    "H2": (1.6, 0.35),
    "H3": (3.1, -0.15),
    "H4": (-1.15, 1.05),
    "H5": (1.85, 1.7),
    "H6": (4.15, 0.85),
    "H7": (-1.25, -1.05),
}

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")

def radius(n):
    return 0.16 + 0.055 * np.sqrt(n)

for e in edges.itertuples(index=False):
    x0, y0 = pos[e[0]]
    x1, y1 = pos[e.to]
    ax.plot([x0, x1], [y0, y1], color="#666666", lw=0.7, zorder=1)
    # mutation ticks perpendicular to the edge
    dx, dy = x1 - x0, y1 - y0
    length = np.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    for k in range(int(e.mutations)):
        frac = 0.5 + (k - (e.mutations - 1) / 2) * 0.08
        cx, cy = x0 + frac * dx, y0 + frac * dy
        ax.plot([cx - 0.07 * px, cx + 0.07 * px], [cy - 0.07 * py, cy + 0.07 * py],
                color="#222222", lw=0.7, zorder=2)

for r in haps.itertuples(index=False):
    x, y = pos[r.haplotype]
    rad = radius(r.n)
    start = 90.0
    total = r.n
    for pop, col in zip(pops, cols):
        v = getattr(r, pop)
        if v <= 0 or total <= 0:
            continue
        sweep = 360.0 * v / total
        ax.add_patch(Wedge((x, y), rad, start - sweep, start, facecolor=col,
                           edgecolor="white", lw=0.3, zorder=3))
        start -= sweep
    ax.add_patch(Wedge((x, y), rad, 0, 360, facecolor="none", edgecolor="#333333", lw=0.5, zorder=4))
    ax.text(x, y + rad + 0.10, r.haplotype, ha="center", va="bottom", fontsize=6, zorder=5) if r.haplotype == "H5" else ax.text(x, y - rad - 0.12, r.haplotype, ha="center", va="top", fontsize=6, zorder=5)

handles = [Patch(facecolor=c, edgecolor="#333333", label=p) for c, p in zip(cols, pops)]
ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=6)
ax.set_xlim(-2.1, 5.0)
ax.set_ylim(-2.0, 2.5)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
