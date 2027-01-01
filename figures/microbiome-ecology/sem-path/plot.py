"""Structural equation model path diagram with standardized coefficients (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")
pos_col, neg_col = pal[0], pal[3]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
nodes = {
    "Soil pH": (0.12, 0.72),
    "Moisture": (0.12, 0.28),
    "Diversity": (0.50, 0.72),
    "Biomass": (0.50, 0.28),
    "Function": (0.88, 0.50),
}
box_w, box_h = 0.20, 0.14

fig, ax = house.house_figure(cells=cells)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_axis_off()

def edge_point(name, toward):
    x, y = nodes[name]
    tx, ty = toward
    dx, dy = tx - x, ty - y
    if abs(dx) * box_h > abs(dy) * box_w:
        sx = box_w / 2 * (1 if dx > 0 else -1)
        sy = sx * dy / dx if dx else 0
    else:
        sy = box_h / 2 * (1 if dy > 0 else -1)
        sx = sy * dx / dy if dy else 0
    return x + sx, y + sy

for r in d.itertuples(index=False):
    start = edge_point(r[0], nodes[r.to])
    end = edge_point(r.to, nodes[r[0]])
    sig = r.pvalue < 0.05
    col = pos_col if r.estimate >= 0 else neg_col
    if not sig:
        col = "#B0B0B0"
    rad = 0.0
    if {r[0], r.to} == {"Soil pH", "Function"}:
        rad = -0.25
    arrow = FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=8,
        lw=0.6 + 1.6 * abs(r.estimate), color=col,
        connectionstyle=f"arc3,rad={rad}", zorder=2,
    )
    ax.add_patch(arrow)
    mx = (start[0] + end[0]) / 2
    my = (start[1] + end[1]) / 2
    if rad:
        my += 0.16
    star = "*" if sig else ""
    label = f"{r.estimate:+.2f}{star}"
    ax.text(mx, my + 0.035, label, ha="center", va="bottom", fontsize=6.5, color=col, zorder=4)

for name, (x, y) in nodes.items():
    ax.add_patch(FancyBboxPatch(
        (x - box_w / 2, y - box_h / 2), box_w, box_h,
        boxstyle="round,pad=0.008,rounding_size=0.012",
        facecolor="white", edgecolor="#333333", lw=0.7, zorder=3,
    ))
    ax.text(x, y, name, ha="center", va="center", fontsize=7, zorder=4)

ax.text(0.02, 0.04, "Solid colour: P < 0.05; grey: not significant. Blue positive, red negative.",
        ha="left", va="bottom", fontsize=5.5, color="#555555")
house.save_house(fig, "figure", cells=cells)
