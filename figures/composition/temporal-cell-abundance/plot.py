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
type_order = ["CD4 T", "CD8 T", "B", "NK", "Mono", "DC"]
type_cols = {t: PAL[i] for i, t in enumerate(type_order)}
label_cols = dict(type_cols)
label_cols["DC"] = "#1A1A1A"
ci_z = 1.96
label_nudge = {
    "CD4 T": 0.000,
    "CD8 T": 0.000,
    "B": -0.006,
    "NK": 0.008,
    "Mono": 0.006,
    "DC": 0.000,
}
# ----

df = pd.read_csv(HERE / "data.csv")
days = np.sort(df.day.unique())
fig, ax = house.house_figure(cells="2x2")

summary = []
for t in type_order:
    sub = df[df.cell_type == t]
    g = sub.groupby("day").proportion
    mu = g.mean().reindex(days)
    se = g.std(ddof=1).reindex(days) / np.sqrt(g.count().reindex(days))
    lo = mu - ci_z * se
    hi = mu + ci_z * se
    col = type_cols[t]
    ax.fill_between(days, lo, hi, color=col, alpha=0.18, lw=0, zorder=2)
    ax.plot(days, mu, color=col, lw=LW["main"], zorder=3)
    ax.scatter(days, mu, s=house.SCATTER["s"] * 0.55, facecolor=col,
               edgecolor="black", linewidths=house.SCATTER["linewidths"], zorder=4)
    summary.append((t, float(mu.iloc[-1]), label_cols[t]))

# direct labels at the last time point, nudged if two ends sit close
ends = sorted(summary, key=lambda r: r[1])
placed = []
for t, y, col in ends:
    y_lab = y + label_nudge[t]
    for prev in placed:
        if abs(y_lab - prev) < 0.018:
            y_lab = prev + 0.018
    placed.append(y_lab)
    ax.text(days[-1] + 0.6, y_lab, t, color=col, fontsize=7, ha="left", va="center")

ax.set_xlim(days[0] - 0.8, days[-1] + 5.2)
ax.set_ylim(0.02, 0.36)
ax.set_xticks(days)
ax.set_xlabel("Day")
ax.set_ylabel("Proportion")
ax.text(0.02, 0.98, "mean +/- 95% CI, n = 4", transform=ax.transAxes,
        ha="left", va="top", fontsize=7, color=GREY["mid"])
house.save_house(fig, HERE / "figure")
