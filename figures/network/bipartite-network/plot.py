"""Bipartite network of samples and taxa (house style). Simulated data.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")
sample_col, taxon_col = pal[0], pal[2]

d = pd.read_csv(Path(__file__).with_name("data.csv"))
samples = list(dict.fromkeys(d["sample"]))
taxa = list(dict.fromkeys(d["taxon"]))
sy = {s: float(len(samples) - 1 - i) for i, s in enumerate(samples)}
ty = {t: float(len(taxa) - 1 - i) * (len(samples) - 1) / max(len(taxa) - 1, 1) for i, t in enumerate(taxa)}

fig, ax = house.house_figure(cells=cells)
wmax = d.weight.max()
for r in d.itertuples(index=False):
    ax.plot([0, 1], [sy[r.sample], ty[r.taxon]], color="#8A8A8A",
            lw=0.4 + 1.6 * r.weight / wmax, alpha=0.55, zorder=1)

for s in samples:
    ax.scatter([0], [sy[s]], s=46, color=sample_col, zorder=3, edgecolors="white", linewidths=0.4)
    ax.text(-0.06, sy[s], s, ha="right", va="center", fontsize=7, color=sample_col)
for t in taxa:
    ax.scatter([1], [ty[t]], s=46, color=taxon_col, zorder=3, edgecolors="white", linewidths=0.4)
    ax.text(1.06, ty[t], t, ha="left", va="center", fontsize=7, color=taxon_col)

ax.text(0, max(sy.values()) + 0.7, "Samples", ha="center", va="bottom", fontsize=8, color=sample_col)
ax.text(1, max(ty.values()) + 0.7, "Taxa", ha="center", va="bottom", fontsize=8, color=taxon_col)
ax.set_xlim(-0.55, 1.55)
ax.set_ylim(-0.6, max(len(samples), len(taxa)) + 0.3)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
