import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "styles" / "python"))
import house  # noqa: E402

house.apply_house_style()
GREY = house.pv_palette("house_grey")
WARM = house.house_cmap("house_warm")
LW = house.LW_PT

# ---- parameters
pair_order = [
    "CCL5-CCR5", "CXCL10-CXCR3", "IL7-IL7R", "TNF-TNFRSF1A",
    "IFNG-IFNGR1", "TGFB1-TGFBR2", "CD40LG-CD40", "HLA-DRA-CD4",
]
route_order = [
    "Mono>CD4 T", "Mono>CD8 T", "DC>CD4 T", "DC>CD8 T",
    "NK>Mono", "CD8 T>Mono", "B>CD4 T", "CD4 T>B",
]
p_cut = 0.05
size_min = 10
size_max = 72
# ----

df = pd.read_csv(HERE / "data.csv")
df = df[df.pair.isin(pair_order) & df.route.isin(route_order)].copy()
df["x"] = df.route.map({r: i for i, r in enumerate(route_order)})
df["y"] = df.pair.map({p: i for i, p in enumerate(pair_order)})
df["nlp"] = -np.log10(df.pvalue.clip(lower=1e-6))
nlp_max = max(3.0, float(df.nlp.max()))

fig, ax = house.house_figure(cells="4x2")
norm = Normalize(vmin=0.0, vmax=float(np.ceil(df.strength.max() * 2) / 2))
sig = df.pvalue <= p_cut
ns = ~sig
ax.scatter(df.loc[ns, "x"], df.loc[ns, "y"],
           s=size_min + (size_max - size_min) * (df.loc[ns, "nlp"] / nlp_max),
           c=GREY["light"], linewidths=0.3, edgecolors=GREY["ref"], zorder=2)
ax.scatter(df.loc[sig, "x"], df.loc[sig, "y"],
           s=size_min + (size_max - size_min) * (df.loc[sig, "nlp"] / nlp_max),
           c=df.loc[sig, "strength"], cmap=WARM, norm=norm,
           linewidths=0.3, edgecolors="black", zorder=3)

ax.set_xticks(range(len(route_order)))
ax.set_xticklabels(route_order, rotation=40, ha="right")
ax.set_yticks(range(len(pair_order)))
ax.set_yticklabels(pair_order)
ax.set_xlim(-0.55, len(route_order) + 1.85)
ax.set_ylim(-0.85, len(pair_order) - 0.45)
ax.set_xlabel("Sender > receiver")
ax.set_ylabel("Ligand-receptor pair")
ax.invert_yaxis()

# size key sits inside the frame, to the right of the last route
key_x = len(route_order) + 0.42
ax.text(key_x, -0.08, "-log10 P", fontsize=7, ha="center", va="bottom", color=GREY["text"])
for i, (lab, nlp) in enumerate([("1", 1.0), ("2", 2.0), ("3", 3.0)]):
    yy = 0.70 + i * 0.90
    ax.scatter([key_x], [yy],
               s=size_min + (size_max - size_min) * (nlp / nlp_max),
               c=GREY["mid"], linewidths=0.3, edgecolors="black", zorder=4)
    ax.text(key_x + 0.32, yy, lab, fontsize=7, ha="left", va="center")

cb = fig.colorbar(ScalarMappable(norm=norm, cmap=WARM), ax=ax,
                  fraction=0.046, pad=0.03, shrink=0.55)
cb.set_label("Strength", fontsize=7)
cb.ax.tick_params(labelsize=7, width=LW["tick"], length=1.0 * house.PT_PER_MM)
cb.outline.set_linewidth(LW["frame"])
house.save_house(fig, HERE / "figure")
