import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Circle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
PAL = house.pv_palette("house")
GREY = house.pv_palette("house_grey")
LW = house.LW_PT

# ---- parameters
node_order = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
node_cols = {n: PAL[i] for i, n in enumerate(node_order)}
label_cols = dict(node_cols)
label_cols["DC"] = "#1A1A1A"   # sky fails 3:1 on white
radius = 1.0
node_scale = 0.00095
edge_lw_min = 0.6
edge_lw_max = 3.0
label_radius = 1.38
# ----

edges = pd.read_csv(HERE / "data.csv")
nodes = pd.read_csv(HERE / "data_nodes.csv").set_index("node").reindex(node_order)

ang = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, len(node_order), endpoint=False)
pos = {n: (radius * np.cos(a), radius * np.sin(a)) for n, a in zip(node_order, ang)}

fig, ax = house.house_figure(cells="2x2")
wmin, wmax = float(edges.weight.min()), float(edges.weight.max())

for _, row in edges.iterrows():
    x0, y0 = pos[row.source]
    x1, y1 = pos[row.target]
    lw = edge_lw_min + (edge_lw_max - edge_lw_min) * (row.weight - wmin) / max(wmax - wmin, 1e-9)
    rad = 0.16 if row.source < row.target else -0.16
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>", mutation_scale=7,
        lw=lw, color=node_cols[row.source], alpha=0.78,
        shrinkA=10, shrinkB=11, zorder=2,
    ))

for n in node_order:
    x, y = pos[n]
    r = node_scale * float(nodes.loc[n, "n_cells"])
    ax.add_patch(Circle((x, y), r, facecolor=node_cols[n], edgecolor="black",
                        lw=LW["frame"], zorder=3))
    lx = label_radius * x / radius
    ly = label_radius * y / radius
    ha = "left" if lx > 0.18 else "right" if lx < -0.18 else "center"
    va = "bottom" if ly > 0.18 else "top" if ly < -0.18 else "center"
    ax.text(lx, ly, n, color=label_cols[n], fontsize=8, ha=ha, va=va, zorder=4)

ax.set_xlim(-1.78, 1.78)
ax.set_ylim(-1.78, 1.78)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("")
ax.set_ylabel("")
ax.text(0.02, 0.02, "node size: cell count; edge width: strength",
        transform=ax.transAxes, fontsize=6.5, color=GREY["mid"], ha="left", va="bottom")
house.save_house(fig, HERE / "figure")
