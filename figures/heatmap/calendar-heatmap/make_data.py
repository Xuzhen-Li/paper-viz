"""Simulated daily values for one year. Fixed seed."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(20270124)
dates = pd.date_range("2026-01-01", "2026-12-31", freq="D")
doy = dates.dayofyear.to_numpy()
season = 8 + 6 * np.sin(2 * np.pi * (doy - 80) / 365)
value = season + rng.normal(0, 1.4, size=len(dates))
pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "value": np.round(value, 2)}).to_csv(
    Path(__file__).with_name("data.csv"), index=False
)
