"""Phylogeny with ancestral-state probabilities at internal nodes (house style).
Simulated data. Pie size is constant; slices are the probability of each state.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Wedge, Circle

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")
states = ["State A", "State B", "State C"]
cols = {"State A": pal[0], "State B": pal[1], "State C": pal[2]}
prob_cols = ["p_state_a", "p_state_b", "p_state_c"]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
parent, age, tip, children = {}, {}, {}, {}
tip_state, probs = {}, {}
for r in d.itertuples(index=False):
    parent[r.node] = r.parent if isinstance(r.parent, str) and r.parent else None
    age[r.node] = float(r.age)
    tip[r.node] = bool(int(r.is_tip))
    children.setdefault(r.node, [])
    tip_state[r.node] = r.tip_state if isinstance(r.tip_state, str) else ""
    probs[r.node] = [float(r.p_state_a), float(r.p_state_b), float(r.p_state_c)]
for node, par in parent.items():
    if par:
        children.setdefault(par, []).append(node)
root = [n for n, p in parent.items() if p is None][0]

order, y = [], {}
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

def draw(n):
    kids = children.get(n, [])
    if kids:
        ys = [y[c] for c in kids]
        ax.plot([age[n], age[n]], [min(ys), max(ys)], color="#4A4A4A", lw=1.0, zorder=1)
    for c in kids:
        ax.plot([age[n], age[c]], [y[c], y[c]], color="#4A4A4A", lw=1.0, zorder=1)
        draw(c)
draw(root)

# pies at internal nodes, in axes coordinates via scatter size approximation
# Use wedges in data coordinates; x and y scales differ, so draw pies in display space.
fig.canvas.draw()
trans = ax.transData
inv = ax.transData.inverted()

def pie(node, radius_pt=7.5):
    x, yy = age[node], y[node]
    cx, cy = trans.transform((x, yy))
    r = radius_pt * fig.dpi / 72.0
    start = 90.0
    ps = probs[node]
    total = sum(ps) or 1.0
    for p, name in zip(ps, states):
        if p <= 0:
            continue
        sweep = 360.0 * p / total
        # wedge expects display? Wedge is in data coords. Convert circle points.
        wedge = Wedge((x, yy), 0.01, start - sweep, start, facecolor=cols[name], edgecolor="white", lw=0.3)
        ax.add_patch(wedge)
        start -= sweep

# Better: draw pies using a fixed data radius after matching aspect roughly.
# Compute data radius corresponding to 7 pt.
x0, y0 = trans.transform((0, 0))
x1, _ = trans.transform((1, 0))
_, y1 = trans.transform((0, 1))
dx = abs(x1 - x0)
dy = abs(y1 - y0)
rpt = 6.2 * fig.dpi / 72.0

def pie_data(node):
    x, yy = float(age[node]), float(y[node])
    # ellipse radii so the pie looks circular on screen
    rx = rpt / dx
    ry = rpt / dy
    start = 90.0
    ps = probs[node]
    total = sum(ps) or 1.0
    for p, name in zip(ps, states):
        if p <= 0:
            continue
        sweep = 360.0 * p / total
        theta = np.linspace(np.deg2rad(start - sweep), np.deg2rad(start), 24)
        xs = [x] + list(x + rx * np.cos(theta))
        ys = [yy] + list(yy + ry * np.sin(theta))
        ax.fill(xs, ys, color=cols[name], zorder=3, lw=0)
        start -= sweep
    # outline
    theta = np.linspace(0, 2 * np.pi, 60)
    ax.plot(x + rx * np.cos(theta), yy + ry * np.sin(theta), color="white", lw=0.4, zorder=4)

for n in parent:
    if not tip[n]:
        pie_data(n)

for t in order:
    ax.scatter([0], [y[t]], s=28, color=cols[tip_state[t]], zorder=3, edgecolors="white", linewidths=0.3)
    ax.text(-0.35, y[t], t, ha="left", va="center", fontsize=7)

for i, name in enumerate(states):
    ax.scatter([root_age - 0.2], [len(order) - 0.55 - i * 0.55], s=26, color=cols[name], zorder=3)
    ax.text(root_age - 0.45, len(order) - 0.55 - i * 0.55, name, ha="left", va="center", fontsize=7, color=cols[name])

ax.set_xlim(root_age + 0.8, -2.3)
ax.set_ylim(-0.6, len(order) + 0.15)
ax.set_xlabel("Time before present")
ax.set_yticks([])
for side in ("left", "right", "top"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)
house.save_house(fig, "figure", cells=cells)
