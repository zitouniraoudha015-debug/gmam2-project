"""M2 anomaly detection: read-only access to saved outputs + one fusion refresh.

Three detectors (Isolation Forest, robust STL, robust Z/MAD) are produced by their
own scripts and saved under ``data/models_output/m2/detectors/``. The fusion step
(``fusion_m2.py``) combines their saved outputs into one status per month and writes
``data/models_output/m2/fusion/``. This module serves those files to the API.

Refresh has three modes. ``fusion`` (default) re-runs ONLY the fusion and its validation
tables from the saved detector outputs (a few seconds). ``detectors`` and ``full`` also run
the detectors on their input data first (see ``runs.py``): STL and robust-z for
``detectors``, plus Isolation Forest for ``full``.

No synthetic fallback: a missing file is reported as unavailable, never invented.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from . import fusion_m2

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "models_output" / "m2"
DETECTORS = OUT / "detectors"
FUSION = OUT / "fusion"
VALIDATION = FUSION / "validation"

SERIES = {
    "consumption": {"final": "anomalies_finales_consommation.csv"},
    "production": {"final": "anomalies_finales_production.csv"},
}
STATUSES = ("anomalie_confirmee", "anomalie_candidate", "aucune_anomalie_detectee", "non_evaluable")

_lock = threading.Lock()


# ----------------------------------------------------------------- helpers
def _json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _clean(value: Any) -> Any:
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if not np.isfinite(value) else float(value)
    if value is pd.NA or value is pd.NaT:
        return None
    return value


def _records(df: pd.DataFrame) -> list[dict]:
    return [{k: _clean(v) for k, v in row.items()} for row in df.to_dict("records")]


def _csv(path: Path) -> pd.DataFrame | None:
    return pd.read_csv(path) if path.is_file() else None


def _check_series(name: str) -> str:
    if name not in SERIES:
        raise ValueError(f"Unknown series '{name}'. Use one of: {', '.join(SERIES)}.")
    return name


def _source_files() -> dict[str, Path]:
    files: dict[str, Path] = {}
    for series_name, cfg in fusion_m2.SERIES.items():
        for key in ("if_csv", "stl_csv", "z_xlsx"):
            files[f"{series_name}.{key}"] = DETECTORS / cfg[key]
    return files


def _inputs_changed(info: dict | None) -> bool | None:
    """True when a detector file differs from the one the saved fusion was built from."""
    if not info:
        return None
    try:
        for series_name, block in info["series"].items():
            for key, recorded in block["sources_sha256"].items():
                path = DETECTORS / fusion_m2.SERIES[series_name][key]
                if not path.is_file() or fusion_m2.sha256(path) != recorded:
                    return True
        return False
    except (KeyError, OSError):
        return None


# ------------------------------------------------------------------ status
def status() -> dict:
    info = _json(FUSION / "run_info_fusion.json")
    missing = [name for name, p in _source_files().items() if not p.is_file()]
    for series_name, cfg in SERIES.items():
        if not (FUSION / cfg["final"]).is_file():
            missing.append(f"fusion.{series_name}")
    from . import runs
    contract = _json(DETECTORS / "M2_imen/results/contract/run_metadata.json") or {}
    stl = {s: _json(DETECTORS / f"STL_decomposition/output/{s}/run_info_stl.json") or {} for s in SERIES}
    return {
        "available": not missing and info is not None,
        "missing": missing,
        "fusion": {
            "version": (info or {}).get("fusion_version"),
            "generated_utc": (info or {}).get("generated_utc"),
            "rule": (info or {}).get("rule"),
            "inputs_changed_since_fusion": _inputs_changed(info),
        },
        "detectors": {
            "isolation_forest": {k: contract.get(k) for k in
                                 ("run_id", "model_version", "status", "dataset_version")},
            "stl": {s: {k: v.get(k) for k in ("run_id", "model_version", "dataset_version", "status")}
                    for s, v in stl.items()},
            "z_robust": {"note": "Excel outputs only; no run metadata or source code supplied."},
        },
        "last_run": runs.latest_run(),
        "demo": False,
    }


# ---------------------------------------------------------------- overview
def overview() -> dict:
    info = _json(FUSION / "run_info_fusion.json")
    if not info:
        return {"available": False, "demo": False}
    series_out = {}
    for name, cfg in SERIES.items():
        df = _csv(FUSION / cfg["final"])
        if df is None:
            continue
        warnings = df["warnings"].fillna("")
        series_out[name] = {
            "n_months": int(len(df)),
            "period": [df["month"].min(), df["month"].max()],
            "status_counts": {s: int((df["final_status"] == s).sum()) for s in STATUSES},
            "single_detector_candidates": int(
                df["candidate_type"].fillna("").str.startswith("signal_unique").sum()),
            "months_with_three_detectors": int((df["detectors_available"] == 3).sum()),
            "proxy_series_months": int(warnings.str.contains("serie_proxy_STL").sum()),
            "covid_window_months": int(warnings.str.contains("fenetre_COVID").sum()),
        }
    return {
        "available": True,
        "demo": False,
        "fusion_version": info.get("fusion_version"),
        "generated_utc": info.get("generated_utc"),
        "rule": info.get("rule"),
        "to_diagnose": info.get("to_diagnose"),
        "series": series_out,
        "validation": _json(VALIDATION / "validation_summary.json"),
        "caveats": [
            "No ground truth exists: validation measures stability and consistency, not precision or recall.",
            "'Confirmed' means statistical agreement between two detector families, not a proven real anomaly.",
            "STL and robust Z are the same family (robust residual + MAD); only Isolation Forest is independent.",
            "Absence of a signal is not proof of normality, especially where fewer than 3 detectors were available.",
        ],
    }


# ------------------------------------------------------------------ series
def _actuals(name: str) -> pd.DataFrame:
    """Observed values (and STL expected values) per month, for charting only."""
    cfg = fusion_m2.SERIES[name]
    frames = []
    stl = _csv(DETECTORS / cfg["stl_csv"])
    if stl is not None and {"month", "actual_gwh"} <= set(stl.columns):
        frames.append(stl[[c for c in ("month", "actual_gwh", "expected_stl_gwh") if c in stl.columns]])
    z_path = DETECTORS / cfg["z_xlsx"]
    if z_path.is_file():
        z = pd.read_excel(z_path)
        col = "Conso" if "Conso" in z.columns else "Production"
        z["month"] = z["Annee"].astype(int).astype(str) + "-" + z["Mois"].astype(int).astype(str).str.zfill(2)
        frames.append(z[["month", col]].rename(columns={col: "actual_gwh"}))
    if not frames:
        return pd.DataFrame(columns=["month", "actual_gwh", "expected_stl_gwh"])
    both = pd.concat(frames, ignore_index=True).drop_duplicates("month", keep="first")
    if "expected_stl_gwh" not in both.columns:
        both["expected_stl_gwh"] = np.nan
    return both


def series(name: str) -> dict:
    _check_series(name)
    final = _csv(FUSION / SERIES[name]["final"])
    if final is None:
        return {"available": False, "series": name, "demo": False, "items": []}
    cols = ["month", "final_status", "priority_level", "candidate_type", "flagging_detectors",
            "available_detectors", "detectors_available", "final_score", "stl_z", "z_robust_value",
            "if_score", "if_threshold", "warnings"]
    df = final[cols].merge(_actuals(name), on="month", how="left")
    return {"available": True, "series": name, "demo": False, "unit": "GWh",
            "total": int(len(df)), "items": _records(df)}


# ------------------------------------------------------------- diagnostics
def diagnostics(series_name: str | None = None, final_status: str | None = None,
                priority: int | None = None, limit: int = 500) -> dict:
    df = _csv(FUSION / "liste_anomalies_a_diagnostiquer.csv")
    if df is None:
        return {"available": False, "demo": False, "items": [], "total": 0}
    if series_name:
        _check_series(series_name)
        label = "consommation" if series_name == "consumption" else "production"
        df = df[df["type_serie"] == label]
    if final_status:
        if final_status not in STATUSES:
            raise ValueError(f"Unknown status '{final_status}'.")
        df = df[df["final_status"] == final_status]
    if priority is not None:
        df = df[df["priority_level"] == priority]
    total = int(len(df))
    return {"available": True, "demo": False, "total": total, "truncated": total > limit,
            "items": _records(df.head(limit))}


# ------------------------------------------------------------- performance
def performance() -> dict:
    """Detector self-tests on INJECTED anomalies. Not comparable across detectors."""
    if_perf = _csv(DETECTORS / "M2_imen/results/contract/detection_performance.csv")
    stl = []
    for s in SERIES:
        df = _csv(DETECTORS / f"STL_decomposition/output/{s}/detection_performance_stl.csv")
        if df is not None:
            df.insert(0, "series", s)
            stl.append(df)
    keep_if = ["series", "c", "injected_sign", "magnitude_pct", "n_eval", "n_injected", "n_draws",
               "precision", "recall", "f1", "false_alarm_rate"]
    keep_stl = ["series", "magnitude_pct", "alert_rule", "threshold", "n_draws", "precision", "recall",
                "f1", "false_alert_rate"]
    return {
        "available": if_perf is not None or bool(stl),
        "demo": False,
        "isolation_forest": _records(if_perf[[c for c in keep_if if c in if_perf.columns]])
        if if_perf is not None else [],
        "stl": _records(pd.concat(stl, ignore_index=True)[keep_stl]) if stl else [],
        "note": ("Injection protocols differ (IF: 20% of months, +/- sign, 1000 draws, evaluated months only; "
                 "STL: about 8% of months, + sign, 100 draws), so the two tables are not comparable. The Z "
                 "detector has no performance table. None of this measures the fusion."),
    }


def validation_names() -> list[str]:
    return sorted(p.stem for p in VALIDATION.glob("*.csv")) if VALIDATION.is_dir() else []


def validation_dataset(name: str, limit: int = 2000) -> dict:
    allowed = validation_names()
    if name not in allowed:
        raise ValueError(f"Unknown validation table '{name}'. Available: {', '.join(allowed) or 'none'}.")
    df = pd.read_csv(VALIDATION / f"{name}.csv")
    return {"available": True, "demo": False, "name": name, "columns": list(df.columns),
            "total": int(len(df)), "items": _records(df.head(limit))}


# ----------------------------------------------------------------- refresh
def _rebuild_fusion() -> dict:
    """Recompute fusion + validation tables from the saved detector outputs.

    Builds everything in a temporary folder first, then copies the files in, so a
    failed run cannot leave the dashboard with half-written results. The caller holds ``_lock``.
    """
    missing = [str(p.relative_to(DETECTORS)) for p in _source_files().values() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Detector output files missing: " + ", ".join(missing))
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        tmp_dir = Path(tmp)
        fusion_m2.run(DETECTORS, tmp_dir)
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("validate_fusion.py")),
             "--m2-root", str(DETECTORS), "--out-dir", str(tmp_dir)],
            capture_output=True, text=True, timeout=300, cwd=str(ROOT))
        if proc.returncode != 0:
            raise RuntimeError("Validation step failed: " + (proc.stderr or proc.stdout)[-400:])
        FUSION.mkdir(parents=True, exist_ok=True)
        for item in tmp_dir.iterdir():
            dest = FUSION / item.name
            if item.is_dir():
                shutil.rmtree(dest, ignore_errors=True)
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
    info = _json(FUSION / "run_info_fusion.json") or {}
    return {"generated_utc": info.get("generated_utc"), "series": info.get("series"),
            "to_diagnose": info.get("to_diagnose")}


def refresh(mode: str = "fusion") -> dict:
    """``fusion``: recompute the fusion from the saved detector outputs (synchronous).

    ``detectors`` / ``full``: run the detectors on their input data, then the fusion, in a
    background thread (see runs.py); the result carries the run manifest to poll.
    """
    if mode != "fusion":
        from . import runs
        return runs.request_run(mode)
    if not _lock.acquire(blocking=False):
        return {"accepted": False, "reason": "locked"}
    try:
        return {"accepted": True, **_rebuild_fusion()}
    finally:
        _lock.release()
