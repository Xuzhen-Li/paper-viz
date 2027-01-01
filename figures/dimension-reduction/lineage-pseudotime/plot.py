"""Gene expression along pseudotime, split by lineage (house style). Simulated data.
Smooth curves are LOWESS-like local means over ordered pseudotime.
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

d = pd.read_csv(Path(__file__).with_name("data.csv"))
lineages = list(dict.fromkeys(d.lineage))

fig, ax = house.house_figure(cells=cells)
for i, lin in enumerate(lineages):
    sub = d[d.lineage == lin].sort_values("pseudotime")
    x = sub.pseudotime.to_numpy()
    y = sub.expression.to_numpy()
    ax.scatter(x, y, s=8, color=pal[i], alpha=0.35, linewidths=0, zorder=2)
    # moving average
    k = 15
    ys = np.convolve(y, np.ones(k) / k, mode="valid")
    xs = np.convolve(x, np.ones(k) / k, mode="valid")
    ax.plot(xs, ys, color=pal[i], lw=1.4, label=lin, zorder=3)

ax.set_xlabel("Pseudotime")
ax.set_ylabel("Expression")
ax.legend(frameon=False, fontsize=6, loc="upper left")
house.save_house(fig, "figure", cells=cells)
