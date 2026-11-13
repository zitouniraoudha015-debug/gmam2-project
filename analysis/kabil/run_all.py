"""Run the whole kabil analysis: cleaning -> chart batches -> checks.   python -m analysis.kabil.run_all   (from the repo root)"""
from __future__ import annotations
import importlib, sys
from . import clean, check

BATCHES = ["batch1_electricity", "batch2_gas", "batch3_energy_prices", "batch4_infrastructure"]

if __name__ == "__main__":
    df, conf, log = clean.load_tidy()
    clean.write_report(df, conf, log)
    print(f"cleaned: {len(df)} rows")
    for b in BATCHES:
        print(f"== {b}")
        importlib.import_module(f"analysis.kabil.{b}")          # each batch runs on import (writes JSON+PNG, index, gallery)
    sys.exit(1 if check.check() else 0)
