"""Robust z-score detector (M2 detector 1), scoring step.

Input : <src_dir>/<series>_residuals.xlsx  (columns Annee, Mois, <value>, Seuil, Residu)
        Seuil is the expected value and Residu = actual - Seuil, computed upstream by the
        detector's expected-value model. That model's script is not part of the project, so it
        is NOT recomputed here; this step re-scores the residuals.
Rule  : Z_robuste = 0.6745 * (Residu - median) / MAD ;  Anomalie = |Z_robuste| > 3.5
Output: <out_dir>/output_<series>_z_robust.xlsx (same layout, read by fusion)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

Z_CONST, Z_THRESHOLD = 0.6745, 3.5
SERIES = ("consumption", "production")


def score(df: pd.DataFrame) -> pd.DataFrame:
    if "Residu" not in df.columns:
        raise ValueError("column 'Residu' missing")
    resid = pd.to_numeric(df["Residu"], errors="raise")
    med = resid.median()
    mad = (resid - med).abs().median()
    if not np.isfinite(mad) or mad == 0:
        raise ValueError("MAD of the residuals is zero: robust z-score undefined")
    out = df.copy()
    out["Z_robuste"] = Z_CONST * (resid - med) / mad
    out["Anomalie"] = out["Z_robuste"].abs() > Z_THRESHOLD
    return out


def run_series(src: Path, dst: Path) -> dict:
    if not src.exists():
        raise FileNotFoundError(f"z_robust source not found: {src}")
    sheet = pd.ExcelFile(src).sheet_names[0]
    df = pd.read_excel(src, sheet_name=0)
    for col in ("Annee", "Mois"):
        if col not in df.columns:
            raise ValueError(f"{src.name}: column '{col}' missing")
    if df.duplicated(["Annee", "Mois"]).any():
        raise ValueError(f"{src.name}: duplicate months")
    scored = score(df)
    with pd.ExcelWriter(dst) as xl:
        scored.to_excel(xl, sheet_name=sheet, index=False)
    return {"n_months": int(len(scored)), "n_anomalies": int(scored["Anomalie"].sum())}


def run_all(src_dir: Path, out_dir: Path) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    for s in SERIES:
        info = run_series(Path(src_dir) / f"{s}_residuals.xlsx", out_dir / f"output_{s}_z_robust.xlsx")
        parts.append(f"{s} {info['n_months']} months / {info['n_anomalies']} anomalies")
    return "robust z (|z|>3.5): " + ", ".join(parts)
