"""Gene clustering dendrogram with module colour band (house style). Simulated data.
Modules are cut from the hierarchical clustering of correlation distance.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from scipy.spatial.distance import squareform

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"
n_modules = 3

house.apply_house_style()
pal = house.pv_palette("house")
mod_cols = [pal[0], pal[1], pal[2], "#BDBDBD"]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
genes = d["gene"].tolist()
X = d.drop(columns=["gene"]).to_numpy(dtype=float)
corr = np.corrcoef(X)
dist = 1 - corr
np.fill_diagonal(dist, 0)
dist = (dist + dist.T) / 2
Z = linkage(squareform(dist, checks=False), method="average")
labels = fcluster(Z, t=n_modules, criterion="maxclust")

fig, ax = house.house_figure(cells=cells)
dn = dendrogram(Z, labels=genes, no_plot=True, color_threshold=0)
# draw dendrogram lines
for xs, ys in zip(dn["icoord"], dn["dcoord"]):
    ax.plot(xs, ys, color="#4A4A4A", lw=0.8)

leaf_order = dn["leaves"]
# colour band under leaves
ymax = max(max(v) for v in dn["dcoord"])
band_top = -0.04 * ymax
band_bot = -0.12 * ymax
for i, leaf in enumerate(leaf_order):
    x = 5 + 10 * i
    col = mod_cols[(labels[leaf] - 1) % len(mod_cols)]
    ax.add_patch(plt_rect := __import__("matplotlib").patches.Rectangle(
        (x - 4.2, band_bot), 8.4, band_top - band_bot, facecolor=col, edgecolor="none"
    ))

ax.set_xticks([5 + 10 * i for i in range(len(leaf_order))])
ax.set_xticklabels([genes[i] for i in leaf_order], rotation=90, fontsize=6)
ax.set_ylabel("Correlation distance")
ax.set_xlim(0, 10 * len(leaf_order))
ax.set_ylim(band_bot - 0.02 * ymax, ymax * 1.05)
ax.spines["bottom"].set_visible(False)
ax.tick_params(axis="x", length=0)

# module labels
seen = {}
for i, leaf in enumerate(leaf_order):
    m = int(labels[leaf])
    seen.setdefault(m, []).append(i)
house.save_house(fig, "figure", cells=cells)
