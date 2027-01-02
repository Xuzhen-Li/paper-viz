import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
GREY = house.pv_palette("house_grey")
WARM = house.house_cmap("house_warm")
LW = house.LW_PT

# ---- parameters
genes = ["CD3D", "CD8A", "MS4A1", "LYZ"]
point_size = 4.0
vmax = 3.0
low_cut = 0.15          # expression at or below this stays light grey
# ----

df = pd.read_csv(HERE / "data.csv")
fig, axes = house.house_figure(cells="2x2", nrows=2, ncols=2)
axes = np.atleast_1d(axes).ravel()
norm = Normalize(vmin=0.0, vmax=vmax)

for i, (ax, gene, tag) in enumerate(zip(axes, genes, "abcd")):
    expr = df[gene].to_numpy()
    order = np.argsort(expr)
    x = df.umap1.to_numpy()[order]
    y = df.umap2.to_numpy()[order]
    e = expr[order]
    low = e <= low_cut
    ax.scatter(x[low], y[low], s=point_size, c=GREY["light"], linewidths=0, zorder=1)
    ax.scatter(x[~low], y[~low], s=point_size, c=e[~low], cmap=WARM, norm=norm,
               linewidths=0, zorder=2)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("UMAP 1" if i >= 2 else "")
    ax.set_ylabel("UMAP 2" if i % 2 == 0 else "")
    ax.set_aspect("equal", adjustable="datalim")
    house.add_house_tag(ax, tag)
    ax.text(0.04, 0.96, gene, transform=ax.transAxes, ha="left", va="top",
            fontsize=8, fontstyle="italic", color=GREY["text"])

cb = fig.colorbar(ScalarMappable(norm=norm, cmap=WARM), ax=list(axes),
                  fraction=0.046, pad=0.04, shrink=0.72)
cb.set_label("Expression", fontsize=7)
cb.ax.tick_params(labelsize=7, width=LW["tick"], length=1.0 * house.PT_PER_MM)
cb.outline.set_linewidth(LW["frame"])
house.save_house(fig, HERE / "figure")
