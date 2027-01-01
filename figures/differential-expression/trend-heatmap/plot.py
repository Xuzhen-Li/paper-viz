"""Time-course trend lines aligned with a clustered expression heatmap (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
clusters = list(dict.fromkeys(d.cluster))
times = sorted(d.time.unique())
col = {c: pal[i] for i, c in enumerate(clusters)}

fig, axes = house.house_figure(cells=cells, nrows=len(clusters), ncols=2,
                               gridspec_kw={"width_ratios": [1.15, 1], "hspace": 0.18, "wspace": 0.08})

for i, cl in enumerate(clusters):
    ax = axes[i, 0]
    hx = axes[i, 1]
    sub = d[d.cluster == cl]
    genes = list(dict.fromkeys(sub.gene))
    for g in genes:
        gg = sub[sub.gene == g].sort_values("time")
        ax.plot(gg.time, gg.expression, color=col[cl], lw=0.6, alpha=0.35)
    mean = sub.groupby("time").expression.mean().reindex(times)
    ax.plot(times, mean, color=col[cl], lw=1.6)
    ax.set_ylabel(cl, color=col[cl], fontsize=7)
    ax.set_xticks(times)
    if i < len(clusters) - 1:
        ax.set_xticklabels([])
    else:
        ax.set_xlabel("Time")
    mat = sub.pivot(index="gene", columns="time", values="expression").loc[genes, times]
    hx.imshow(mat.to_numpy(), aspect="auto", cmap=house.house_cmap("house_div"), vmin=-1.8, vmax=1.8)
    hx.set_yticks([])
    hx.set_xticks(range(len(times)))
    if i < len(clusters) - 1:
        hx.set_xticklabels([])
    else:
        hx.set_xticklabels([str(t) for t in times])
        hx.set_xlabel("Time")
    for sp in hx.spines.values():
        sp.set_visible(False)
    hx.tick_params(length=0)

house.save_house(fig, "figure", cells=cells)
