"""Neutral community model: occurrence frequency against mean relative abundance.
Simulated data. The curve is a logistic fit in log10 abundance, with a residual band.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
x = np.log10(d.mean_abundance.to_numpy())
y = d.occurrence.to_numpy()

def logistic(xx, a, b):
    return 1 / (1 + np.exp(-(a + b * xx)))

popt, _ = curve_fit(logistic, x, y, p0=[6, 2])
pred = logistic(x, *popt)
resid = y - pred
band = 1.96 * np.std(resid)
above = resid > band
below = resid < -band
within = ~(above | below)

grid = np.linspace(x.min(), x.max(), 200)
fit = logistic(grid, *popt)

fig, ax = house.house_figure(cells=cells)
ax.fill_between(grid, np.clip(fit - band, 0, 1), np.clip(fit + band, 0, 1),
                color="#D9D9D9", alpha=0.8, lw=0, zorder=1)
ax.plot(grid, fit, color="#333333", lw=0.9, zorder=2)
ax.scatter(x[within], y[within], s=12, color="#9A9A9A", linewidths=0, zorder=3, label="Within band")
ax.scatter(x[above], y[above], s=14, color=pal[0], linewidths=0, zorder=4, label="Above prediction")
ax.scatter(x[below], y[below], s=14, color=pal[3], linewidths=0, zorder=4, label="Below prediction")
ax.set_xlabel("log10 mean relative abundance")
ax.set_ylabel("Occurrence frequency")
ax.set_ylim(-0.03, 1.05)
ax.legend(frameon=False, fontsize=6, loc="upper left")
house.save_house(fig, "figure", cells=cells)
