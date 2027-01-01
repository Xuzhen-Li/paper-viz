"""Simulated taxonomic cladogram with group-enriched taxa. Fixed seed."""
from pathlib import Path
import pandas as pd

# parent empty for root. group: enriched group or blank.
rows = [
    ("Bacteria", "", "kingdom", ""),
    ("Firmicutes", "Bacteria", "phylum", "A"),
    ("Bacteroidetes", "Bacteria", "phylum", "B"),
    ("Proteobacteria", "Bacteria", "phylum", ""),
    ("Bacilli", "Firmicutes", "class", "A"),
    ("Clostridia", "Firmicutes", "class", ""),
    ("Bacteroidia", "Bacteroidetes", "class", "B"),
    ("Gammaproteobacteria", "Proteobacteria", "class", ""),
    ("Lactobacillales", "Bacilli", "order", "A"),
    ("Bacillales", "Bacilli", "order", ""),
    ("Clostridiales", "Clostridia", "order", ""),
    ("Bacteroidales", "Bacteroidia", "order", "B"),
    ("Enterobacterales", "Gammaproteobacteria", "order", ""),
    ("Lactobacillus", "Lactobacillales", "genus", "A"),
    ("Streptococcus", "Lactobacillales", "genus", ""),
    ("Bacillus", "Bacillales", "genus", ""),
    ("Clostridium", "Clostridiales", "genus", ""),
    ("Bacteroides", "Bacteroidales", "genus", "B"),
    ("Prevotella", "Bacteroidales", "genus", "B"),
    ("Escherichia", "Enterobacterales", "genus", ""),
]
pd.DataFrame(rows, columns=["taxon", "parent", "rank", "enriched"]).to_csv(
    Path(__file__).with_name("data.csv"), index=False
)
