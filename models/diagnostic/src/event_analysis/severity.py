"""Severity tiers for anomaly episodes, built from M2 evidence only.

confirmed : at least one month confirmed by the M2 fusion rule
strong    : not confirmed, but max abs STL z >= STRONG_Z
moderate  : STRONG_Z > max abs STL z >= MODERATE_Z
weak      : below MODERATE_Z (or no z available)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STRONG_Z, MODERATE_Z = 3.0, 2.0
TIER_ORDER = ["confirmed", "strong", "moderate", "weak"]


def tier_for(n_confirmed: int, max_abs_z: float) -> str:
    if n_confirmed >= 1:
        return "confirmed"
    if not np.isfinite(max_abs_z):
        return "weak"
    return "strong" if max_abs_z >= STRONG_Z else "moderate" if max_abs_z >= MODERATE_Z else "weak"


def severity_table(episodes: pd.DataFrame, anoms: pd.DataFrame) -> pd.DataFrame:
    """One row per episode: tier, best M2 priority, most detectors agreeing in any month."""
    a = anoms.assign(_n=anoms["flagging_detectors"].fillna("").apply(lambda s: len([x for x in str(s).split(";") if x])))
    rows = []
    for ep in episodes.itertuples():
        months = pd.to_datetime(pd.Series(str(ep.anomalous_months).split(";")), format="%Y-%m")
        g = a[(a["type_serie"] == ep.series) & (a["month"].isin(months))]
        rows.append({"episode_id": ep.episode_id,
                     "severity_tier": tier_for(int(ep.n_confirmed), float(ep.max_abs_stl_z)),
                     "m2_best_priority": int(ep.best_priority),
                     "m2_max_detectors_agree": int(g["_n"].max()) if len(g) else 0})
    return pd.DataFrame(rows)


def months_in_tiers(episodes: pd.DataFrame, tiers: list[str]) -> set[tuple[str, pd.Timestamp]]:
    out = set()
    for ep in episodes[episodes["severity_tier"].isin(tiers)].itertuples():
        for m in str(ep.anomalous_months).split(";"):
            out.add((ep.series, pd.Timestamp(m + "-01")))
    return out
