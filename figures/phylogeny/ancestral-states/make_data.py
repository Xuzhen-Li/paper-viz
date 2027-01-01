"""Simulated tree with discrete tip states and ancestral-state probabilities. Fixed seed."""
from pathlib import Path
import pandas as pd

# Internal node probabilities are simulated summaries, not a fitted reconstruction.
rows = [
    # node, parent, age, tip, state, p_a, p_b, p_c
    ("root", "", 10.0, 0, "", 0.62, 0.28, 0.10),
    ("n1", "root", 6.4, 0, "", 0.81, 0.14, 0.05),
    ("n2", "root", 7.1, 0, "", 0.18, 0.70, 0.12),
    ("n3", "n1", 3.2, 0, "", 0.90, 0.07, 0.03),
    ("n4", "n1", 2.6, 0, "", 0.55, 0.40, 0.05),
    ("n5", "n2", 4.0, 0, "", 0.10, 0.78, 0.12),
    ("n6", "n2", 3.5, 0, "", 0.08, 0.22, 0.70),
    ("A1", "n3", 0.0, 1, "State A", 1, 0, 0),
    ("A2", "n3", 0.0, 1, "State A", 1, 0, 0),
    ("A3", "n4", 0.0, 1, "State A", 1, 0, 0),
    ("B1", "n4", 0.0, 1, "State B", 0, 1, 0),
    ("B2", "n5", 0.0, 1, "State B", 0, 1, 0),
    ("B3", "n5", 0.0, 1, "State B", 0, 1, 0),
    ("C1", "n6", 0.0, 1, "State C", 0, 0, 1),
    ("C2", "n6", 0.0, 1, "State C", 0, 0, 1),
    ("B4", "n2", 0.0, 1, "State B", 0, 1, 0),
]
df = pd.DataFrame(rows, columns=["node", "parent", "age", "is_tip", "tip_state", "p_state_a", "p_state_b", "p_state_c"])
df.to_csv(Path(__file__).with_name("data.csv"), index=False)
