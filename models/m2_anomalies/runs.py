"""M2 detector runs: every detector on its input data, then the fusion.

    m1_inputs   link M1: record the M1 backtest run_id (optional; STL works from the M1 master alone)
    stl         robust STL, consumption + production   (cleaned series + M1 master data)
    if          Isolation Forest, walk-forward         (data/models_input/m2/*_monthly_clean.csv)
    z_robust    robust z-score re-scoring of the saved residual workbooks
    fusion      pipeline._rebuild_fusion(): fusion + validation tables (the existing refresh)

Modes (POST /api/v1/m2/refresh?mode=...):
    fusion     existing behaviour, fusion only, synchronous (handled in pipeline.refresh)
    detectors  m1_inputs, stl, z_robust, fusion  (reuses the last Isolation Forest results)
    full       m1_inputs, stl, if, z_robust, fusion (Isolation Forest takes about 10-25 minutes)

Each detector builds its outputs in a temporary folder and replaces the saved ones only on
success, so a failed run never leaves the dashboard with half-written results. Progress is
written to data/models_output/m2/app_runs/<run_id>/run_manifest.json.
No synthetic fallback: a missing input fails its step with a message.

    py -m models.m2_anomalies.runs run --mode detectors
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from . import pipeline
from .detectors import m1_bridge
from .detectors import z_robust_detector

HERE = Path(__file__).resolve().parent
DET = HERE / "detectors"
IN = pipeline.ROOT / "data" / "models_input" / "m2"
M1_BACKTEST = pipeline.ROOT / "data" / "models_output" / "m1" / "model_evaluation" / "backtest_predictions.csv"
MASTER = IN / "master_monthly_tunisia.csv"
OOS = IN / "oos_residuals_tunisia.csv"
STL_IN = IN / "stl"
Z_IN = IN / "z_robust"
IF_PROCESSED = [IN / "consommation_monthly_clean.csv", IN / "production_monthly_clean.csv"]
IF_RAW = IN / "isolation_forest" / "raw"
IF_SRC = DET / "isolation_forest" / "src"
IF_SCRIPTS = ("residuals.py", "isolation_forest.py", "export_contract.py")
IF_CONTRACT_FILES = ("anomalies_tunisia.csv", "anomalies_tunisia_production.csv", "detection_performance.csv",
                     "diagnostic_alerts.csv", "run_metadata.json")
SERIES_FOLDERS = ("consumption", "production")


class StepError(RuntimeError):
    pass


# ================================================================ helpers
def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def input_files() -> list:
    return [MASTER, OOS, STL_IN / "consumption_monthly_cleaned.csv", STL_IN / "production_monthly_cleaned.csv",
            *IF_PROCESSED, *sorted(IF_RAW.glob("*")), Z_IN / "consumption_residuals.xlsx",
            Z_IN / "production_residuals.xlsx"]


def dataset_version() -> str:
    h = hashlib.sha256()
    for p in input_files():
        if p.is_file():
            h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()[:12]


def _need(paths: list) -> None:
    missing = [str(p) for p in paths if not Path(p).is_file()]
    if missing:
        raise FileNotFoundError("Input files missing: " + ", ".join(missing))


def _run_cmd(cmd: list, cwd: Path, timeout: int) -> str:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    name = Path(str(cmd[1])).name if len(cmd) > 1 else str(cmd[0])
    try:
        proc = subprocess.run([str(c) for c in cmd], cwd=str(cwd), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except subprocess.TimeoutExpired as exc:
        raise StepError(f"{name} timed out after {timeout}s") from exc
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-6:]
        raise StepError(f"{name} exited {proc.returncode}: " + " | ".join(tail))
    lines = [ln.strip() for ln in (proc.stdout or "").strip().splitlines() if ln.strip()]
    return " | ".join(lines[-2:])


def _replace_dir(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)


# ================================================================ steps
def step_m1_inputs() -> str:
    _need([MASTER])
    if not M1_BACKTEST.exists():
        m1_bridge.write_empty_oos(OOS)
        return "M1 backtest not found: STL runs from the M1 master data alone (no M1 run_id recorded)"
    info = m1_bridge.build_oos(M1_BACKTEST, OOS)
    return (f"M1 master data + M1 run {', '.join(info['m1_run_ids'])} "
            f"({info['n_months']} out-of-sample months {info['first_month']}..{info['last_month']})")


def step_stl() -> str:
    _need([MASTER, OOS, STL_IN / "consumption_monthly_cleaned.csv", STL_IN / "production_monthly_cleaned.csv"])
    with tempfile.TemporaryDirectory(dir=pipeline.OUT) as tmp:
        out = Path(tmp) / "stl"
        msg = _run_cmd([sys.executable, DET / "stl" / "stl_runner.py", "--cleaned-dir", STL_IN, "--master", MASTER,
                        "--oos", OOS, "--out-dir", out, "--dataset-version", dataset_version()],
                       DET / "stl", timeout=1800)
        for s in SERIES_FOLDERS:
            if not (out / s / "detector_stl.csv").is_file():
                raise StepError(f"STL produced no output for {s}")
        for s in SERIES_FOLDERS:
            _replace_dir(out / s, pipeline.DETECTORS / "STL_decomposition" / "output" / s)
    return msg


def step_if() -> str:
    _need(IF_PROCESSED + sorted(IF_RAW.glob("*")))
    if len(list(IF_RAW.glob("*"))) < 2:
        raise FileNotFoundError(f"Isolation Forest raw files missing in {IF_RAW}")
    with tempfile.TemporaryDirectory(dir=pipeline.OUT) as tmp:
        work = Path(tmp) / "if"
        (work / "src").mkdir(parents=True)
        (work / "data" / "processed").mkdir(parents=True)
        (work / "data" / "external").mkdir(parents=True)
        for f in IF_SRC.glob("*.py"):
            shutil.copy2(f, work / "src" / f.name)
        for f in IF_PROCESSED:
            shutil.copy2(f, work / "data" / "processed" / f.name)
        for f in IF_RAW.glob("*"):
            shutil.copy2(f, work / "data" / "external" / f.name)
        for script in IF_SCRIPTS:
            _run_cmd([sys.executable, work / "src" / script], work, timeout=3600)
        contract = work / "results" / "contract"
        missing = [n for n in IF_CONTRACT_FILES if not (contract / n).is_file()]
        if missing:
            raise StepError("Isolation Forest produced no " + ", ".join(missing))
        dest = pipeline.DETECTORS / "M2_imen" / "results" / "contract"
        dest.mkdir(parents=True, exist_ok=True)
        for n in IF_CONTRACT_FILES:
            shutil.copy2(contract / n, dest / n)
    meta = json.loads((dest / "run_metadata.json").read_text(encoding="utf-8"))
    return f"Isolation Forest run {meta.get('run_id')} ({meta.get('status')})"


def step_z_robust() -> str:
    _need([Z_IN / "consumption_residuals.xlsx", Z_IN / "production_residuals.xlsx"])
    with tempfile.TemporaryDirectory(dir=pipeline.OUT) as tmp:
        msg = z_robust_detector.run_all(Z_IN, Path(tmp))
        dest = pipeline.DETECTORS / "z_robust"
        dest.mkdir(parents=True, exist_ok=True)
        for s in z_robust_detector.SERIES:
            shutil.copy2(Path(tmp) / f"output_{s}_z_robust.xlsx", dest / f"output_{s}_z_robust.xlsx")
    return msg


def step_fusion() -> str:
    info = pipeline._rebuild_fusion()
    return f"fusion: {info['to_diagnose']['n_rows']} months to diagnose"


STEPS = [
    ("m1_inputs", "Link M1 data and run", step_m1_inputs),
    ("stl", "Robust STL (consumption + production)", step_stl),
    ("if", "Isolation Forest (walk-forward)", step_if),
    ("z_robust", "Robust z-score", step_z_robust),
    ("fusion", "Fusion and validation tables", step_fusion),
]
MODES = {
    "detectors": {"m1_inputs", "stl", "z_robust", "fusion"},
    "full": {"m1_inputs", "stl", "if", "z_robust", "fusion"},
}


# ================================================================ run state
_ACTIVE: Optional[str] = None


def _runs_dir() -> Path:
    return pipeline.OUT / "app_runs"


def _write_run(m: dict) -> None:
    d = _runs_dir() / m["run_id"]
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / "run_manifest.json.tmp"
    tmp.write_text(json.dumps(m, indent=2), encoding="utf-8")
    for attempt in range(10):                       # atomic swap; Windows can briefly lock a file being read
        try:
            os.replace(tmp, d / "run_manifest.json")
            return
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.05)


def _new_run(mode: str) -> dict:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    run_id = "M2-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    return {
        "run_id": run_id, "mode": mode, "status": "RUNNING", "started_utc": _now(), "finished_utc": None,
        "dataset_version": dataset_version(),
        "steps": [{"name": n, "label": label, "status": "PENDING" if n in MODES[mode] else "SKIPPED",
                   "seconds": None, "message": ""} for n, label, _ in STEPS],
    }


def _execute(m: dict) -> None:
    failed = False
    for (_name, _label, fn), st in zip(STEPS, m["steps"]):
        if st["status"] == "SKIPPED":
            continue
        if failed:
            st["status"] = "NOT_RUN"
            continue
        st["status"] = "RUNNING"
        _write_run(m)
        t0 = time.time()
        try:
            st["message"] = fn() or ""
            st["status"] = "SUCCEEDED"
        except Exception as exc:                                       # noqa: BLE001 - recorded in the manifest
            st["status"], st["message"], failed = "FAILED", f"{type(exc).__name__}: {exc}", True
        st["seconds"] = round(time.time() - t0, 1)
        _write_run(m)
    m["status"] = "FAILED" if failed else "SUCCEEDED"
    m["finished_utc"] = _now()
    _write_run(m)


def run_blocking(mode: str = "detectors") -> dict:
    """Synchronous run (CLI and tests). Raises RuntimeError if another M2 run is in progress."""
    if not pipeline._lock.acquire(blocking=False):
        raise RuntimeError("an M2 run is already in progress")
    global _ACTIVE
    try:
        m = _new_run(mode)
        _ACTIVE = m["run_id"]
        pipeline.OUT.mkdir(parents=True, exist_ok=True)
        _write_run(m)
        _execute(m)
        return m
    finally:
        _ACTIVE = None
        pipeline._lock.release()


def request_run(mode: str) -> dict:
    """Start a run in a background thread; returns immediately. Same lock as the fusion refresh."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    if not pipeline._lock.acquire(blocking=False):
        return {"accepted": False, "reason": "locked"}
    global _ACTIVE
    try:
        m = _new_run(mode)
        pipeline.OUT.mkdir(parents=True, exist_ok=True)
        _write_run(m)
    except Exception:
        pipeline._lock.release()
        raise
    _ACTIVE = m["run_id"]

    def _worker() -> None:
        global _ACTIVE
        try:
            _execute(m)
        finally:
            _ACTIVE = None
            pipeline._lock.release()

    threading.Thread(target=_worker, name=m["run_id"], daemon=True).start()
    return {"accepted": True, "run": m}


def latest_run() -> Optional[dict]:
    base = _runs_dir()
    if not base.exists():
        return None
    folders = sorted(p for p in base.iterdir() if (p / "run_manifest.json").exists())
    for folder in reversed(folders):
        try:
            m = json.loads((folder / "run_manifest.json").read_text(encoding="utf-8"))
            break
        except (OSError, ValueError):
            continue                                   # unreadable manifest: fall back to the previous run
    else:
        return None
    if m["status"] == "RUNNING" and m["run_id"] != _ACTIVE:
        m["status"] = "INTERRUPTED"                    # the server stopped mid-run
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="TEIP M2: run the detectors on their input data, then the fusion")
    ap.add_argument("command", choices=["run", "status"])
    ap.add_argument("--mode", choices=sorted(MODES), default="detectors")
    a = ap.parse_args(argv)
    if a.command == "status":
        print(json.dumps(latest_run(), indent=2))
        return 0
    m = run_blocking(a.mode)
    for st in m["steps"]:
        print(f"{st['status']:>10}  {st['name']:<10} {'' if st['seconds'] is None else st['seconds']:>7}  {st['message']}")
    return 0 if m["status"] == "SUCCEEDED" else 1


if __name__ == "__main__":
    sys.exit(main())
