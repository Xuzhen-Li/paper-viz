"""Simulated enrichment circle table. Fixed seed."""
from pathlib import Path
import pandas as pd

rows = [
    ("GO:A", "BP", 120, 18, 12, 0.0004),
    ("GO:B", "BP", 80, 9, 11, 0.0012),
    ("GO:C", "BP", 64, 14, 4, 0.0035),
    ("GO:D", "MF", 46, 6, 8, 0.0080),
    ("GO:E", "MF", 38, 10, 3, 0.0150),
    ("GO:F", "CC", 52, 7, 6, 0.0065),
    ("GO:G", "CC", 30, 4, 5, 0.0220),
    ("GO:H", "BP", 90, 5, 9, 0.0095),
]
pd.DataFrame(rows, columns=["term", "ontology", "background", "up", "down", "pvalue"]).to_csv(
    Path(__file__).with_name("data.csv"), index=False
)
