import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
PAL = house.pv_palette("house")
GREY = house.pv_palette("house_grey")
LW = house.LW_PT

# ---- parameters
cluster_order = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
gene_order = ["CD3D", "IL7R", "CD8A", "GNLY", "NKG7", "MS4A1", "LYZ", "FCER1A"]
cluster_cols = {c: PAL[i] for i, c in enumerate(cluster_order)}
violin_half = 0.38
kde_bw = 0.22
n_grid = 80
# ----


def kde1d(values, grid, bw):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if values.size == 0:
        return np.zeros_like(grid)
    z = (grid[:, None] - values[None, :]) / bw
    dens = np.exp(-0.5 * z * z).mean(axis=1)
    return dens


df = pd.read_csv(HERE / "data.csv")
fig, ax = house.house_figure(cells="4x2")

n_g = len(gene_order)
row_h = 1.0
gap = 0.18
ymax_expr = 4.0

for i, gene in enumerate(gene_order):
    y_base = (n_g - 1 - i) * (row_h + gap)
    sub = df[df.gene == gene]
    for j, cl in enumerate(cluster_order):
        vals = sub.loc[sub.cluster == cl, "expression"].to_numpy()
        grid = np.linspace(0.0, ymax_expr, n_grid)
        dens = kde1d(vals, grid, kde_bw)
        peak = dens.max()
        if peak > 0:
            dens = dens / peak * violin_half
        y = y_base + grid / ymax_expr * row_h
        ax.fill_betweenx(y, j - dens, j + dens, color=cluster_cols[cl], lw=0, alpha=0.92, zorder=2)
        ax.plot(j - dens, y, color="black", lw=0.35, zorder=3)
        ax.plot(j + dens, y, color="black", lw=0.35, zorder=3)
        med = float(np.median(vals)) if vals.size else 0.0
        y_med = y_base + med / ymax_expr * row_h
        ax.plot([j - 0.12, j + 0.12], [y_med, y_med], color="white", lw=0.8, zorder=4, solid_capstyle="butt")
    ax.text(-0.72, y_base + 0.50 * row_h, gene, ha="right", va="center", fontsize=7, color=GREY["text"])

ax.set_xlim(-1.55, len(cluster_order) - 0.45)
ax.set_ylim(-0.12, n_g * (row_h + gap) - gap + 0.08)
ax.set_xticks(range(len(cluster_order)))
ax.set_xticklabels(cluster_order)
ax.set_yticks([])
ax.set_xlabel("Cluster")
ax.set_ylabel("Marker gene")
for spine in ("left",):
    ax.spines[spine].set_visible(True)
ax.tick_params(axis="y", length=0)
house.save_house(fig, HERE / "figure")
