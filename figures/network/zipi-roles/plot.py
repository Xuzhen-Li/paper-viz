"""Zi-Pi plot of network node roles (house style). Simulated data.
Thresholds: Zi = 2.5 and Pi = 0.62.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import pandas as pd

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"
zi_cut = 2.5
pi_cut = 0.62

house.apply_house_style()
pal = house.pv_palette("house")
role_col = {
    "Peripheral": "#8C8C8C",
    "Connector": pal[0],
    "Module hub": pal[1],
    "Network hub": pal[3],
}

d = pd.read_csv(Path(__file__).with_name("data.csv"))

def role(zi, pi):
    if zi > zi_cut and pi > pi_cut:
        return "Network hub"
    if zi > zi_cut:
        return "Module hub"
    if pi > pi_cut:
        return "Connector"
    return "Peripheral"

d["role"] = [role(z, p) for z, p in zip(d.zi, d.pi)]
fig, ax = house.house_figure(cells=cells)
for name in ["Peripheral", "Connector", "Module hub", "Network hub"]:
    sub = d[d.role == name]
    ax.scatter(sub.pi, sub.zi, s=22, color=role_col[name], edgecolors="white", linewidths=0.3, zorder=3)
ax.axvline(pi_cut, color="#666666", lw=0.6, ls=(0, (3, 2)))
ax.axhline(zi_cut, color="#666666", lw=0.6, ls=(0, (3, 2)))
ax.set_xlabel("Among-module connectivity (Pi)")
ax.set_ylabel("Within-module connectivity (Zi)")
ax.set_xlim(-0.02, 1.0)
ymin = min(-2.6, float(d.zi.min()) - 0.3)
ax.set_ylim(ymin, max(4.0, float(d.zi.max()) + 0.4))

# role names in corners
ax.text(0.02, ax.get_ylim()[0] + 0.15, "Peripheral", color=role_col["Peripheral"], fontsize=7, ha="left", va="bottom")
ax.text(0.98, ax.get_ylim()[0] + 0.15, "Connector", color=role_col["Connector"], fontsize=7, ha="right", va="bottom")
ax.text(0.02, ax.get_ylim()[1] - 0.12, "Module hub", color=role_col["Module hub"], fontsize=7, ha="left", va="top")
ax.text(0.98, ax.get_ylim()[1] - 0.12, "Network hub", color=role_col["Network hub"], fontsize=7, ha="right", va="top")
house.save_house(fig, "figure", cells=cells)
