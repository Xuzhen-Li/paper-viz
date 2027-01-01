"""Gene-pathway Sankey beside an enrichment bubble plot (house style). Simulated data.
Run from this directory: python3 plot.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

STYLES = Path(__file__).resolve().parents[3] / "styles" / "python"
sys.path.insert(0, str(STYLES))
import house  # noqa: E402

cells = "3x2"

house.apply_house_style()
pal = house.pv_palette("house")

d = pd.read_csv(Path(__file__).with_name("data.csv"))
terms = list(dict.fromkeys(d.term))
genes = list(dict.fromkeys(d.gene))
term_col = {t: pal[i % 6] for i, t in enumerate(terms)}
summary = d.drop_duplicates("term").set_index("term").loc[terms]

fig, axes = house.house_figure(cells=cells, nrows=1, ncols=2, gridspec_kw={"width_ratios": [1.35, 1]})
ax, bx = axes


def stack(names, weights, gap=0.18):
    total = sum(weights[n] for n in names) + gap * (len(names) - 1)
    y = total
    spans = {}
    for n in names:
        h = weights[n]
        spans[n] = (y - h, y)
        y = y - h - gap
    return spans, total

gene_w = d.groupby("gene").size().to_dict()
term_w = d.groupby("term").size().to_dict()
gene_span, gtotal = stack(genes, gene_w)
term_span, ttotal = stack(terms, term_w)
top = max(gtotal, ttotal)

gene_cursor = {g: gene_span[g][1] for g in genes}
term_cursor = {t: term_span[t][1] for t in terms}

for g in genes:
    y0, y1 = gene_span[g]
    ax.add_patch(Rectangle((0.0, y0), 0.08, y1 - y0, facecolor="#D9D9D9", edgecolor="none"))
    ax.text(-0.03, (y0 + y1) / 2, g, ha="right", va="center", fontsize=6)
for t in terms:
    y0, y1 = term_span[t]
    ax.add_patch(Rectangle((1.0, y0), 0.08, y1 - y0, facecolor=term_col[t], edgecolor="none"))
    ax.text(1.12, (y0 + y1) / 2, t, ha="left", va="center", fontsize=6.5, color=term_col[t])

for r in d.itertuples(index=False):
    g1 = gene_cursor[r.gene]
    g0 = g1 - 1
    gene_cursor[r.gene] = g0
    t1 = term_cursor[r.term]
    t0 = t1 - 1
    term_cursor[r.term] = t0
    verts = [
        (0.08, g1), (0.45, g1), (0.63, t1), (1.00, t1),
        (1.00, t0), (0.63, t0), (0.45, g0), (0.08, g0),
        (0.08, g1),
    ]
    codes = [
        MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4,
        MPath.LINETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4,
        MPath.CLOSEPOLY,
    ]
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=term_col[r.term], edgecolor="none", alpha=0.35))

ax.set_xlim(-0.28, 1.55)
ax.set_ylim(-0.3, top + 0.3)
ax.set_axis_off()

ys = np.arange(len(terms))[::-1]
sizes = 40 + 28 * summary["count"].to_numpy()
bx.scatter(summary["ratio"], ys, s=sizes, c=-np.log10(summary["pvalue"]),
           cmap=house.house_cmap("house_warm"), edgecolors="#333333", linewidths=0.3, zorder=3)
bx.set_yticks(ys)
bx.set_yticklabels(terms)
bx.set_xlabel("Gene ratio")
bx.set_xlim(0, float(summary["ratio"].max()) * 1.55)
bx.set_ylim(-0.7, len(terms) - 0.3)
# Count sits clear of the bubble, to its right.
for y, term in zip(ys, terms):
    bx.annotate(
        str(int(summary.loc[term, "count"])),
        xy=(float(summary.loc[term, "ratio"]), y),
        xytext=(14, 0),
        textcoords="offset points",
        va="center",
        ha="left",
        fontsize=6,
        color="#333333",
    )
bx.text(0.98, 0.02, "Number: gene count", transform=bx.transAxes, ha="right", va="bottom", fontsize=6, color="#555555")
house.save_house(fig, "figure", cells=cells)
