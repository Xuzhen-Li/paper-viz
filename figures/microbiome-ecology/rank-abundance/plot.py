"""Rank-abundance curves for three communities (house style). Simulated data.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x1"

house.apply_house_style()
pal = house.pv_palette("house")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
comms = list(dict.fromkeys(d.community))

fig, ax = house.house_figure(cells=cells)
for i, c in enumerate(comms):
    sub = d[d.community == c].sort_values("rank")
    ax.plot(sub["rank"], sub.relative_abundance, color=pal[i], lw=1.1, marker="o",
            markersize=2.4, label=c)
ax.set_yscale("log")
ax.set_xlabel("Species rank")
ax.set_ylabel("Relative abundance")
ax.legend(frameon=False, fontsize=6)
house.save_house(fig, "figure", cells=cells)
