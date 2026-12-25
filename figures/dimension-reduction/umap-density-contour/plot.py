import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
GREY = house.pv_palette("house_grey")
WARM = house.house_cmap("house_warm")
LW = house.LW_PT

# ---- parameters
conditions = ["Control", "Stimulated"]
bandwidth = 0.42
n_grid = 90
n_levels = 7
point_alpha = 0.18
# ----


def kde2d(x, y, gx, gy, bw):
    X, Y = np.meshgrid(gx, gy)
    dx = X.ravel()[:, None] - x[None, :]
    dy = Y.ravel()[:, None] - y[None, :]
    dens = np.exp(-0.5 * (dx * dx + dy * dy) / (bw * bw)).mean(axis=1)
    return dens.reshape(X.shape)


df = pd.read_csv(HERE / "data.csv")
pad = 0.6
xlim = (df.umap1.min() - pad, df.umap1.max() + pad)
ylim = (df.umap2.min() - pad, df.umap2.max() + pad)
gx = np.linspace(*xlim, n_grid)
gy = np.linspace(*ylim, n_grid)

fig, axes = house.house_figure(cells="2x1", nrows=1, ncols=2)
for ax, cond, tag in zip(np.atleast_1d(axes).ravel(), conditions, "ab"):
    d = df[df.condition == cond]
    dens = kde2d(d.umap1.to_numpy(), d.umap2.to_numpy(), gx, gy, bandwidth)
    dens = dens / dens.max()
    ax.contourf(gx, gy, dens, levels=np.linspace(0.08, 1.0, n_levels), cmap=WARM, zorder=1)
    ax.contour(gx, gy, dens, levels=np.linspace(0.18, 0.92, 5), colors="black",
               linewidths=LW["ref"], zorder=2)
    ax.scatter(d.umap1, d.umap2, s=3.2, c=GREY["dark"], alpha=point_alpha, linewidths=0, zorder=3)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("UMAP 1")
    ax.set_ylabel("UMAP 2")
    house.add_house_tag(ax, tag)
    ax.text(0.04, 0.96, cond, transform=ax.transAxes, ha="left", va="top", fontsize=8)

house.save_house(fig, HERE / "figure")
