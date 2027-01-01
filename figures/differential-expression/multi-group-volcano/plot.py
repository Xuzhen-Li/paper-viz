"""Multi-group differential volcano-style strip plot (house style). Simulated data.
Each x cluster is one comparison; y is log2 fold change.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x1"
fc_cut = 1.0
p_cut = 0.05

house.apply_house_style()
pal = house.pv_palette("house")
up_col, down_col, ns_col = pal[3], pal[0], "#C8C8C8"

d = pd.read_csv(Path(__file__).with_name("data.csv"))
comps = list(dict.fromkeys(d.comparison))
rng = np.random.default_rng(7)

fig, ax = house.house_figure(cells=cells)
for i, c in enumerate(comps):
    sub = d[d.comparison == c]
    x = i + rng.uniform(-0.28, 0.28, size=len(sub))
    sig_up = (sub.log2fc >= fc_cut) & (sub.pvalue < p_cut)
    sig_dn = (sub.log2fc <= -fc_cut) & (sub.pvalue < p_cut)
    ns = ~(sig_up | sig_dn)
    ax.scatter(x[ns.to_numpy()], sub.log2fc[ns], s=8, color=ns_col, linewidths=0, zorder=2)
    ax.scatter(x[sig_up.to_numpy()], sub.log2fc[sig_up], s=10, color=up_col, linewidths=0, zorder=3)
    ax.scatter(x[sig_dn.to_numpy()], sub.log2fc[sig_dn], s=10, color=down_col, linewidths=0, zorder=3)
    ax.plot([i - 0.36, i + 0.36], [0, 0], color="#444444", lw=0.6, zorder=1)

ax.axhline(fc_cut, color="#888888", lw=0.5, ls=(0, (3, 2)))
ax.axhline(-fc_cut, color="#888888", lw=0.5, ls=(0, (3, 2)))
ax.set_xticks(range(len(comps)))
ax.set_xticklabels(comps)
ax.set_ylabel("log2 fold change")
ax.set_xlim(-0.6, len(comps) - 0.4)
ax.text(len(comps) - 0.45, fc_cut + 0.15, "Up", color=up_col, ha="right", va="bottom", fontsize=7)
ax.text(len(comps) - 0.45, -fc_cut - 0.15, "Down", color=down_col, ha="right", va="top", fontsize=7)
house.save_house(fig, "figure", cells=cells)
