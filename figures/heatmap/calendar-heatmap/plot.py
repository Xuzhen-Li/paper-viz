"""Calendar heatmap of daily values for one year (house style). Simulated data.
Weeks run left to right; weekdays run top to bottom, Monday first.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "4x2"

house.apply_house_style()

d = pd.read_csv(Path(__file__).with_name("data.csv"), parse_dates=["date"])
d = d.sort_values("date")
start = d.date.min()
# Monday = 0
week0 = start - pd.Timedelta(days=int(start.dayofweek))

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")
cmap = house.house_cmap("house_warm")
vmin, vmax = float(d.value.min()), float(d.value.max())

for r in d.itertuples(index=False):
    week = int((r.date - week0).days // 7)
    dow = int(r.date.dayofweek)
    color = cmap((r.value - vmin) / (vmax - vmin))
    ax.add_patch(Rectangle((week, 6 - dow), 0.92, 0.92, facecolor=color, edgecolor="white", lw=0.2))

# month labels at the week of the first day
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for m in range(1, 13):
    first = d.loc[d.date.dt.month == m, "date"].min()
    week = int((first - week0).days // 7)
    ax.text(week + 0.1, 7.25, months[m - 1], ha="left", va="bottom", fontsize=6)

ax.set_yticks([6 - i + 0.46 for i in range(7)])
ax.set_yticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
ax.set_xticks([])
nweeks = int((d.date.max() - week0).days // 7) + 1
ax.set_xlim(-0.2, nweeks + 0.1)
ax.set_ylim(-0.2, 8.0)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)

sm = plt_sm = None
import matplotlib.pyplot as plt
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=vmin, vmax=vmax))
cb = fig.colorbar(sm, ax=ax, fraction=0.025, pad=0.01)
cb.set_label("Value", fontsize=6)
cb.ax.tick_params(labelsize=5.5)
cb.outline.set_linewidth(0.4)
house.save_house(fig, "figure", cells=cells)
