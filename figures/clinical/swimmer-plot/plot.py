"""Swimmer plot of individual treatment duration, response and events (house style).
Simulated data. Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")
resp_col = {"PR": pal[2], "SD": pal[1], "PD": pal[3]}
end_marker = {"Ongoing": ">", "Progression": "o", "Death": "X"}

d = pd.read_csv(Path(__file__).with_name("data.csv")).sort_values("duration")
ev = pd.read_csv(Path(__file__).with_name("events.csv"))
d = d.reset_index(drop=True)

fig, ax = house.house_figure(cells=cells)
for i, r in d.iterrows():
    ax.barh(i, r.duration, height=0.62, color=resp_col[r.response], edgecolor="none", zorder=2)
    ax.scatter([r.duration], [i], marker=end_marker[r.end], s=18, color="#222222", zorder=4)

pos = {p: i for i, p in enumerate(d.patient)}
for r in ev.itertuples(index=False):
    if r.patient not in pos:
        continue
    marker = "D" if r.event == "Response" else "v"
    ax.scatter([r.time], [pos[r.patient]], marker=marker, s=14, color="white",
               edgecolors="#222222", linewidths=0.5, zorder=5)

ax.set_yticks(range(len(d)))
ax.set_yticklabels(d.patient)
ax.set_xlabel("Months from treatment start")
ax.set_xlim(0, float(d.duration.max()) * 1.08)
ax.set_ylim(-0.7, len(d) - 0.3)

handles = [Patch(facecolor=resp_col[k], label=k) for k in ["PR", "SD", "PD"]]
handles += [
    Line2D([0], [0], marker=">", color="none", markerfacecolor="#222222", markeredgecolor="#222222", label="Ongoing", markersize=5),
    Line2D([0], [0], marker="o", color="none", markerfacecolor="#222222", markeredgecolor="#222222", label="Progression", markersize=4),
    Line2D([0], [0], marker="X", color="none", markerfacecolor="#222222", markeredgecolor="#222222", label="Death", markersize=5),
    Line2D([0], [0], marker="D", color="none", markerfacecolor="white", markeredgecolor="#222222", label="Response", markersize=4),
    Line2D([0], [0], marker="v", color="none", markerfacecolor="white", markeredgecolor="#222222", label="Adverse event", markersize=4),
]
ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=5.5, ncol=2)
house.save_house(fig, "figure", cells=cells)
