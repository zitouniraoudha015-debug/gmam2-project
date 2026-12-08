"""Reference list of dated regime / money-law / energy-law events.

Descriptive only: it is a small hand-maintained list (see data/models_input/m2/diagnostic/policy_events.csv,
every row flagged `verified=false` until checked against JORT or another official source),
so it is shown in the dossiers but NOT used in the statistical tests.
Categories: regime, law_money, law_energy.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config.paths import POLICY_CSV

DEFAULT_PATH = POLICY_CSV


def load_policy_events(path=DEFAULT_PATH) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        return pd.DataFrame(columns=["date", "category", "title", "source_note", "verified"])
    df = pd.read_csv(p, parse_dates=["date"])
    if "verified" in df:
        df["verified"] = df["verified"].astype(str).str.lower().eq("true")
    return df.sort_values("date").reset_index(drop=True)


def events_in_window(events: pd.DataFrame, start, end) -> list[dict]:
    """Events dated within [start, end] (inclusive). `end` is the last day of the window."""
    if events.empty:
        return []
    m = (events["date"] >= pd.Timestamp(start)) & (events["date"] <= pd.Timestamp(end))
    return events[m].to_dict("records")
