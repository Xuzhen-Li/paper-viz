"""Tanglegram of two tip-matched trees (house style). Simulated data.
Tips are aligned on facing vertical lines so labels stay outside the branches.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"
label_pad = 0.04

house.apply_house_style()
pal = house.pv_palette("house")
left_col, right_col = pal[0], pal[1]
link_col = "#7A7A7A"

d = pd.read_csv(Path(__file__).with_name("data.csv"))


def build(side):
    sub = d[d.tree == side]
    parent, length, tip, children = {}, {}, {}, {}
    for r in sub.itertuples(index=False):
        parent[r.node] = r.parent if isinstance(r.parent, str) and r.parent else None
        length[r.node] = float(r.branch_length)
        tip[r.node] = bool(int(r.is_tip))
        children.setdefault(r.node, [])
    for node, par in parent.items():
        if par:
            children.setdefault(par, []).append(node)
    root = [n for n, p in parent.items() if p is None][0]
    return root, children, length, tip


def layout(root, children):
    y, order = {}, []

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
    # cladogram depth: distance from the tip, so tips share one x
    height = {}

    def depth_from_tip(n):
        kids = children.get(n, [])
        if not kids:
            height[n] = 0.0
            return 0.0
        height[n] = 1.0 + max(depth_from_tip(c) for c in kids)
        return height[n]

    depth_from_tip(root)
    return y, order, height


def draw_tree(ax, root, children, y, height, tip_x, root_x, color):
    span = height[root] or 1.0

    def xpos(n):
        # tips at tip_x, root at root_x
        return tip_x + (root_x - tip_x) * (height[n] / span)

    segs = []

    def walk(n):
        kids = children.get(n, [])
        if not kids:
            return
        xp = xpos(n)
        ys = [y[c] for c in kids]
        segs.append([(xp, min(ys)), (xp, max(ys))])
        for c in kids:
            segs.append([(xp, y[c]), (xpos(c), y[c])])
            walk(c)

    walk(root)
    ax.add_collection(LineCollection(segs, colors=color, linewidths=1.15, zorder=2))
    return xpos


lroot, lch, llen, ltip = build("left")
rroot, rch, rlen, rtip = build("right")
ly, lorder, lh = layout(lroot, lch)
ry, rorder, rh = layout(rroot, rch)
nmax = max(len(lorder), len(rorder))

fig, ax = house.house_figure(cells=cells)
left_tip, left_root = 0.34, 0.02
right_tip, right_root = 0.66, 0.98
lx = draw_tree(ax, lroot, lch, ly, lh, left_tip, left_root, left_col)
rx = draw_tree(ax, rroot, rch, ry, rh, right_tip, right_root, right_col)

for name in lorder:
    ax.text(left_tip + label_pad, ly[name], name, ha="left", va="center", fontsize=6.5, color=left_col)
for name in rorder:
    ax.text(right_tip - label_pad, ry[name], name, ha="right", va="center", fontsize=6.5, color=right_col)

# links start outside the labels
for name in lorder:
    if name not in set(rorder):
        continue
    ax.plot([0.455, 0.545], [ly[name], ry[name]], color=link_col, lw=0.55, zorder=1)

ax.text(left_root, nmax - 0.05, "Tree A", color=left_col, fontsize=8, ha="left", va="bottom")
ax.text(right_root, nmax - 0.05, "Tree B", color=right_col, fontsize=8, ha="right", va="bottom")
ax.set_xlim(-0.01, 1.01)
ax.set_ylim(-0.6, nmax + 0.55)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
