"""Circular phylogeny with an outer discrete-trait ring (house style). Simulated data.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Wedge, Rectangle

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"
open_angle = 28.0

house.apply_house_style()
pal = house.pv_palette("house")
clade_cols = {"Clade A": pal[0], "Clade B": pal[1], "Clade C": pal[2]}
trait_cols = {"Habitat 1": pal[3], "Habitat 2": pal[5], "Habitat 3": pal[6]}

d = pd.read_csv(Path(__file__).with_name("data.csv"))
parent, length, children = {}, {}, {}
clade, trait = {}, {}
for r in d.itertuples(index=False):
    parent[r.node] = r.parent if isinstance(r.parent, str) and r.parent else None
    length[r.node] = float(r.branch_length)
    children.setdefault(r.node, [])
    clade[r.node] = r.clade if isinstance(r.clade, str) else ""
    trait[r.node] = r.trait if isinstance(r.trait, str) else ""
for node, par in parent.items():
    if par:
        children.setdefault(par, []).append(node)
root = [n for n, p in parent.items() if p is None][0]

order = []
def leaf_order(n):
    kids = children.get(n, [])
    if not kids:
        order.append(n)
        return
    for c in kids:
        leaf_order(c)
leaf_order(root)

nleaf = len(order)
span = 360.0 - open_angle
angles = {name: np.deg2rad(90 - open_angle / 2 - (i + 0.5) * span / nleaf) for i, name in enumerate(order)}

radius = {root: 0.0}
def set_radius(n):
    for c in children.get(n, []):
        radius[c] = radius[n] + max(length[c], 0.15)
        set_radius(c)
set_radius(root)
tip_r = max(radius[t] for t in order)
for t in order:
    radius[t] = tip_r

ang = dict(angles)
def set_angle(n):
    kids = children.get(n, [])
    if not kids:
        return ang[n]
    vals = [set_angle(c) for c in kids]
    ang[n] = float(np.mean(vals))
    return ang[n]
set_angle(root)

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")

def xy(r, a):
    return r * np.cos(a), r * np.sin(a)

def branch_color(n):
    leaves = []
    def collect(k):
        if not children.get(k):
            leaves.append(k)
            return
        for c in children[k]:
            collect(c)
    collect(n)
    cols = {clade[t] for t in leaves}
    if len(cols) == 1:
        return clade_cols[next(iter(cols))]
    return "#4D4D4D"

def draw(n):
    kids = children.get(n, [])
    if not kids:
        return
    a0 = min(ang[c] for c in kids)
    a1 = max(ang[c] for c in kids)
    ts = np.linspace(a0, a1, 48)
    rr = radius[n]
    ax.plot(rr * np.cos(ts), rr * np.sin(ts), color="#4D4D4D", lw=0.9, solid_capstyle="round")
    for c in kids:
        x0, y0 = xy(radius[n], ang[c])
        x1, y1 = xy(radius[c], ang[c])
        ax.plot([x0, x1], [y0, y1], color=branch_color(c), lw=1.05, solid_capstyle="round")
        draw(c)
draw(root)

r0 = tip_r + 0.16
r1 = tip_r + 0.38
half = np.deg2rad(span / nleaf) * 0.40
for t in order:
    a = angles[t]
    ax.add_patch(Wedge((0, 0), r1, np.rad2deg(a - half), np.rad2deg(a + half), width=r1 - r0,
                       facecolor=trait_cols[trait[t]], edgecolor="white", linewidth=0.3))
    lab_r = r1 + 0.14
    x, y = xy(lab_r, a)
    deg = np.rad2deg(a) % 360
    upright = deg < 90 or deg > 270
    rot = deg if upright else deg + 180
    ha = "left" if upright else "right"
    ax.text(x, y, t, rotation=rot, rotation_mode="anchor", ha=ha, va="center", fontsize=6, color="#222222")

# legend in the open sector at the top
ax.text(0, tip_r + 0.72, "Habitat", ha="center", va="center", fontsize=7, color="#333333")
for i, (name, col) in enumerate(trait_cols.items()):
    yy = tip_r + 0.48 - i * 0.22
    ax.add_patch(Rectangle((-0.62, yy - 0.07), 0.14, 0.14, facecolor=col, edgecolor="none"))
    ax.text(-0.42, yy, name, ha="left", va="center", fontsize=6.5, color=col)

lim = tip_r + 1.15
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim + 0.15)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
