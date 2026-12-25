import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
PAL = house.pv_palette("house")
GREY = house.pv_palette("house_grey")
LW = house.LW_PT

# ---- parameters
cluster_order = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
cluster_cols = {c: PAL[i] for i, c in enumerate(cluster_order)}
label_cols = dict(cluster_cols)
label_cols["DC"] = "#1A1A1A"
hull_pad = 0.28
point_size = 5.0
label_nudge = {
    "CD4 T": (-0.15, 0.55),
    "CD8 T": (-0.10, -0.70),
    "B": (0.15, 0.55),
    "NK": (0.00, 0.62),
    "Mono": (0.20, -0.62),
    "DC": (0.10, -0.68),
}
# ----


def convex_hull(pts):
    pts = np.unique(np.asarray(pts, dtype=float), axis=0)
    pts = pts[np.lexsort((pts[:, 1], pts[:, 0]))]
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(tuple(p))
    upper = []
    for p in pts[::-1]:
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(tuple(p))
    return np.array(lower[:-1] + upper[:-1])


def expand_hull(hull, pad):
    c = hull.mean(axis=0)
    v = hull - c
    n = np.linalg.norm(v, axis=1, keepdims=True)
    return hull + pad * v / np.maximum(n, 1e-9)


df = pd.read_csv(HERE / "data.csv")
fig, ax = house.house_figure(cells="2x2")

for cl in cluster_order:
    d = df[df.cluster == cl]
    col = cluster_cols[cl]
    hull = expand_hull(convex_hull(d[["umap1", "umap2"]].to_numpy()), hull_pad)
    ax.add_patch(Polygon(hull, closed=True, facecolor=col, edgecolor=col,
                         alpha=0.12, lw=LW["minor"], zorder=1))
    ax.plot(np.r_[hull[:, 0], hull[0, 0]], np.r_[hull[:, 1], hull[0, 1]],
            color=col, lw=LW["minor"], zorder=2)
    ax.scatter(d.umap1, d.umap2, s=point_size, c=col, linewidths=0, alpha=0.85, zorder=3)
    cx, cy = d.umap1.mean(), d.umap2.mean()
    dx, dy = label_nudge[cl]
    ax.text(cx + dx, cy + dy, cl, color=label_cols[cl], fontsize=8, ha="center", va="center",
            zorder=4,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.4, alpha=0.85))

ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("UMAP 1")
ax.set_ylabel("UMAP 2")
ax.set_aspect("equal", adjustable="datalim")
house.save_house(fig, HERE / "figure")
