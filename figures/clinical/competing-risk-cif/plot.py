"""Competing-risk cumulative incidence curves (house style). Simulated data.
Aalen-Johansen estimator: CIF_k(t) = sum S(t-) * d_k / n_risk.
status: 0 censored, 1 event of interest, 2 competing event.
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


def cif(time, status, cause):
    order = np.argsort(time)
    time = np.asarray(time)[order]
    status = np.asarray(status)[order]
    n = len(time)
    surv = 1.0
    acc = 0.0
    xs = [0.0]
    ys = [0.0]
    i = 0
    while i < n:
        t = time[i]
        j = i
        d_all = 0
        d_k = 0
        while j < n and time[j] == t:
            if status[j] != 0:
                d_all += 1
            if status[j] == cause:
                d_k += 1
            j += 1
        at_risk = n - i
        acc += surv * d_k / at_risk
        surv *= 1 - d_all / at_risk
        xs.append(float(t))
        ys.append(float(acc))
        i = j
    return np.array(xs), np.array(ys)

d = pd.read_csv(Path(__file__).with_name("data.csv"))
groups = list(dict.fromkeys(d.group))
styles = {1: "-", 2: (0, (3, 1.5))}
labels = {1: "event of interest", 2: "competing event"}

fig, ax = house.house_figure(cells=cells)
for i, g in enumerate(groups):
    sub = d[d.group == g]
    for cause in (1, 2):
        xs, ys = cif(sub.time, sub.status, cause)
        ax.step(xs, ys, where="post", color=pal[i], lw=1.2, ls=styles[cause],
                label=f"{g}, {labels[cause]}")
ax.set_xlabel("Time (months)")
ax.set_ylabel("Cumulative incidence")
ax.set_ylim(0, 1)
ax.set_xlim(left=0)
ax.legend(frameon=False, fontsize=5.5, loc="upper left")
house.save_house(fig, "figure", cells=cells)
