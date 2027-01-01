"""Enrichment chord diagram linking genes to terms (house style). Simulated data.
Genes occupy the left arc and terms the right arc. Gene colour encodes log2 fold change.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "2x2"

house.apply_house_style()
pal = house.pv_palette("house")
cmap = house.house_cmap("house_div")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
genes = list(dict.fromkeys(d.gene))
terms = list(dict.fromkeys(d.term))
gene_fc = d.groupby("gene").log2fc.first().to_dict()
term_col = {t: pal[i % 6] for i, t in enumerate(terms)}
gene_deg = d.groupby("gene").size().to_dict()
term_deg = d.groupby("term").size().to_dict()

def spans_on_arc(names, weights, start_deg, end_deg, gap_deg=2.2):
    start = np.deg2rad(start_deg)
    end = np.deg2rad(end_deg)
    direction = 1 if end > start else -1
    total_gap = np.deg2rad(gap_deg) * max(len(names) - 1, 0)
    usable = abs(end - start) - total_gap
    wsum = sum(weights[n] for n in names) or 1
    spans = {}
    a = start
    for name in names:
        w = usable * weights[name] / wsum
        b = a + direction * w
        spans[name] = (a, b) if direction > 0 else (b, a)
        a = b + direction * np.deg2rad(gap_deg)
    return spans

# left arc from 110 deg to 250 deg; right arc from 70 deg to -70 deg
gene_span = spans_on_arc(genes, gene_deg, 112, 248)
term_span = spans_on_arc(terms, term_deg, 68, -68)

fig, ax = house.house_figure(cells=cells)
ax.set_aspect("equal")

def arc(span, radius, color, lw=8):
    ts = np.linspace(span[0], span[1], 40)
    ax.plot(radius * np.cos(ts), radius * np.sin(ts), color=color, lw=lw, solid_capstyle="butt", zorder=3)

fc_vals = np.array([gene_fc[g] for g in genes], dtype=float)
vmax = max(1.0, float(np.max(np.abs(fc_vals))))
for g in genes:
    arc(gene_span[g], 1.0, cmap((gene_fc[g] + vmax) / (2 * vmax)), lw=8)
for t in terms:
    arc(term_span[t], 1.0, term_col[t], lw=8)

def pt(a, rad):
    return np.array([rad * np.cos(a), rad * np.sin(a)])

gene_cursor = {g: min(gene_span[g]) for g in genes}
term_cursor = {t: min(term_span[t]) for t in terms}

for r in d.sort_values(["term", "gene"]).itertuples(index=False):
    gw = abs(gene_span[r.gene][1] - gene_span[r.gene][0]) / gene_deg[r.gene]
    tw = abs(term_span[r.term][1] - term_span[r.term][0]) / term_deg[r.term]
    g0 = gene_cursor[r.gene]
    g1 = g0 + gw
    t0 = term_cursor[r.term]
    t1 = t0 + tw
    gene_cursor[r.gene] = g1
    term_cursor[r.term] = t1
    p0, p1 = pt(g0, 0.94), pt(g1, 0.94)
    q1, q0 = pt(t0, 0.94), pt(t1, 0.94)
    c_left = pt((g0 + g1) / 2, 0.18)
    c_right = pt((t0 + t1) / 2, 0.18)
    verts = [p0, c_left, c_right, q0, q1, c_right, c_left, p1, p0]
    codes = [
        MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4,
        MPath.LINETO,
        MPath.CURVE4, MPath.CURVE4, MPath.CURVE4,
        MPath.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=term_col[r.term], edgecolor="none", alpha=0.32, zorder=1))

def label(span, text, color, radius=1.16):
    a = (span[0] + span[1]) / 2
    x, y = radius * np.cos(a), radius * np.sin(a)
    deg = np.rad2deg(a) % 360
    left_side = 90 < deg < 270
    rot = deg + 180 if left_side else deg
    ha = "right" if left_side else "left"
    ax.text(x, y, text, rotation=rot, rotation_mode="anchor", ha=ha, va="center", fontsize=6.2, color=color)

for g in genes:
    label(gene_span[g], g, "#333333")
for t in terms:
    label(term_span[t], t, term_col[t])

ax.set_xlim(-1.7, 1.7)
ax.set_ylim(-1.45, 1.45)
ax.set_axis_off()
house.save_house(fig, "figure", cells=cells)
