"""Simulated SEM path coefficients. Fixed seed is not needed; values are illustrative."""
from pathlib import Path
import pandas as pd

rows = [
    ("Soil pH", "Diversity", 0.42, 0.004),
    ("Soil pH", "Biomass", 0.18, 0.120),
    ("Moisture", "Diversity", -0.31, 0.021),
    ("Moisture", "Biomass", 0.36, 0.008),
    ("Diversity", "Function", 0.47, 0.001),
    ("Biomass", "Function", 0.29, 0.015),
    ("Soil pH", "Function", 0.11, 0.280),
]
pd.DataFrame(rows, columns=["from", "to", "estimate", "pvalue"]).to_csv(
    Path(__file__).with_name("data.csv"), index=False
)
