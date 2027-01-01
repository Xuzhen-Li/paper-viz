"""Simulated haplotype frequencies by population, plus mutation steps between haplotypes."""
from pathlib import Path
import pandas as pd

haps = pd.DataFrame([
    {"haplotype": "H1", "PopA": 18, "PopB": 4, "PopC": 2},
    {"haplotype": "H2", "PopA": 6, "PopB": 14, "PopC": 1},
    {"haplotype": "H3", "PopA": 2, "PopB": 3, "PopC": 12},
    {"haplotype": "H4", "PopA": 5, "PopB": 1, "PopC": 0},
    {"haplotype": "H5", "PopA": 0, "PopB": 6, "PopC": 3},
    {"haplotype": "H6", "PopA": 1, "PopB": 0, "PopC": 7},
    {"haplotype": "H7", "PopA": 3, "PopB": 2, "PopC": 0},
])
edges = pd.DataFrame([
    {"from": "H1", "to": "H2", "mutations": 1},
    {"from": "H1", "to": "H4", "mutations": 1},
    {"from": "H1", "to": "H7", "mutations": 2},
    {"from": "H2", "to": "H5", "mutations": 1},
    {"from": "H2", "to": "H3", "mutations": 2},
    {"from": "H3", "to": "H6", "mutations": 1},
])
haps.to_csv(Path(__file__).with_name("data.csv"), index=False)
edges.to_csv(Path(__file__).with_name("edges.csv"), index=False)
