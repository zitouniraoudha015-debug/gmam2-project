"""Read the processed files once. The pipeline in src/ produces them; the API only serves them."""
from functools import lru_cache
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"


@lru_cache
def summary() -> dict:
    return json.loads((PROCESSED / "kpi_summary.json").read_text())


@lru_cache
def panel() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "tunisia_energy_panel.csv")
