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
sample_order = ["C1", "C2", "C3", "S1", "S2", "S3"]
type_order = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
type_cols = {t: PAL[i] for i, t in enumerate(type_order)}
# DC sky fails 3:1 on white, so its label uses near-black
label_cols = {t: type_cols[t] for t in type_order}
label_cols["DC"] = "#1A1A1A"
bar_width = 0.62
connector_alpha = 0.28
# ----

df = pd.read_csv(HERE / "data.csv")
tot = df.groupby("sample")["count"].transform("sum")
df = df.assign(prop=df["count"] / tot)
wide = df.pivot(index="sample", columns="cell_type", values="prop").reindex(sample_order)[type_order]

fig, ax = house.house_figure(cells="2x2")
x = np.arange(len(sample_order), dtype=float)
bottoms = np.zeros(len(sample_order))
stack_edges = {t: [] for t in type_order}

for t in type_order:
    h = wide[t].to_numpy()
    ax.bar(x, h, width=bar_width, bottom=bottoms, color=type_cols[t],
           edgecolor="white", linewidth=0.4, zorder=3)
    for i in range(len(sample_order)):
        stack_edges[t].append((bottoms[i], bottoms[i] + h[i]))
    bottoms = bottoms + h

half = bar_width / 2
for i in range(len(sample_order) - 1):
    for t in type_order:
        y0a, y1a = stack_edges[t][i]
        y0b, y1b = stack_edges[t][i + 1]
        poly = np.array([
            [x[i] + half, y0a],
            [x[i + 1] - half, y0b],
            [x[i + 1] - half, y1b],
            [x[i] + half, y1a],
        ])
        ax.add_patch(Polygon(poly, closed=True, facecolor=type_cols[t],
                             edgecolor="none", alpha=connector_alpha, zorder=2))

last = len(sample_order) - 1
for t in type_order:
    y0, y1 = stack_edges[t][last]
    yc = 0.5 * (y0 + y1)
    if (y1 - y0) >= 0.045:
        ax.text(x[last] + half + 0.10, yc, t, color=label_cols[t], fontsize=7,
                ha="left", va="center")

ax.plot([-0.35, 2.35], [1.045, 1.045], color="black", lw=LW["ref"], clip_on=False)
ax.plot([2.65, 5.35], [1.045, 1.045], color="black", lw=LW["ref"], clip_on=False)
ax.text(1.0, 1.06, "Control", ha="center", va="bottom", fontsize=7)
ax.text(4.0, 1.06, "Stimulated", ha="center", va="bottom", fontsize=7)

ax.set_xlim(-0.55, 6.70)
ax.set_ylim(0, 1.14)
ax.set_xticks(x)
ax.set_xticklabels(sample_order)
ax.set_ylabel("Proportion")
ax.set_xlabel("")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1f}"))
house.save_house(fig, HERE / "figure")
