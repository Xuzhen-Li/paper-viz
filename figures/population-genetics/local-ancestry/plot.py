"""Local ancestry painting along one chromosome (house style). Simulated data.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.patches import Patch, Rectangle

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")
ancestries = ["Ancestry 1", "Ancestry 2", "Ancestry 3"]
cols = {a: pal[i] for i, a in enumerate(ancestries)}

d = pd.read_csv(Path(__file__).with_name("data.csv"))
inds = list(dict.fromkeys(d.individual))

fig, ax = house.house_figure(cells=cells)
for i, ind in enumerate(inds):
    sub = d[d.individual == ind]
    y = len(inds) - 1 - i
    for r in sub.itertuples(index=False):
        ax.add_patch(Rectangle((r.start_mb, y - 0.36), r.end_mb - r.start_mb, 0.72,
                               facecolor=cols[r.ancestry], edgecolor="none"))

ax.set_yticks(range(len(inds)))
ax.set_yticklabels(list(reversed(inds)))
ax.set_xlabel("Position (Mb)")
ax.set_xlim(0, float(d.end_mb.max()))
ax.set_ylim(-0.7, len(inds) - 0.3)
handles = [Patch(facecolor=cols[a], label=a) for a in ancestries]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.14), ncol=3,
          frameon=False, fontsize=6, handlelength=0.9)
house.save_house(fig, "figure", cells=cells)
