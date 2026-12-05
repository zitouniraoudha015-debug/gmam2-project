#!/usr/bin/env python3
"""M2 robust-STL detector on the integrated consumption / production series.

Pipeline (see README.md in this folder for the method):
  1. integrate_inputs.build_panel joins four sources by month:
       cleaned consumption + cleaned production      (data/models_input/m2/stl/)
       M1 master  (demand_gwh, ctx_generation_gwh)   (data/models_input/m2/master_monthly_tunisia.csv)
       M1 OOS actuals + run_id (optional)            (data/models_input/m2/oos_residuals_tunisia.csv,
                                                      from M1's backtest by m1_bridge.py; same values as the
                                                      master, adds only the M1 run_id; may be header-only)
  2. build_combined picks one value per month with an explicit priority and provenance.
  3. Robust STL (period 12, seasonal 13, 2 inner / 1 outer iteration) is fitted on each series
     alone; z = 0.6745 (R - median) / MAD on the scored remainders; |z|>3 strong, |z|>2 medium.
     Estimated and corrected_unverified months take part in the fit but are not scored.
  4. Optional simulation: positive 5/10/20 % shocks injected in 8 % of eligible months.

STL fitting/scoring primitives come from STL_decomposition.py (same folder).

    python stl_runner.py --cleaned-dir ... --master ... --oos ... --out-dir output
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import STL_decomposition as core          # noqa: E402  (fit_stl, robust_z, alert_levels, strength, plot, CFG)
import integrate_inputs as ii             # noqa: E402  (build_panel, build_combined)

PROFILES = ("consumption", "production")
NOT_SCORED = {"estimated", "corrected_unverified"}
MODEL_VERSION = "stl_robust_p12_s13_o1_combined_v3"
LEAD_COLUMNS = [
    "month", "country", "detector", "actual_gwh", "expected_stl_gwh", "trend_gwh", "seasonal_gwh",
    "residual_gwh", "residual_pct", "z_robust", "alert_level", "alert_stl", "direction",
    "value_status", "quality_flag", "source_reference", "source_run_id", "selected_source",
    "measurement_basis", "measurement_break", "is_provisional", "run_id", "dataset_version",
    "model_version", "status",
]


def evaluate_masked(s: pd.Series, scored: pd.Series, cfg: dict, meta: dict, draws: int) -> pd.DataFrame:
    """Injected-shock simulation restricted to scored, non-COVID months; STL refitted per draw."""
    rng = np.random.default_rng(cfg["eval_seed"])
    lo, hi = (pd.Timestamp(x) for x in cfg["eval_exclude"])
    pool = [m for m in s.index if scored.get(m, False) and not (lo <= m <= hi)]
    k = max(1, round(cfg["eval_share"] * len(pool)))
    thresholds = {"medium_or_strong": cfg["z_medium"], "strong": cfg["z_strong"]}
    scored_idx = scored.index[scored]
    rows = []
    for mag in cfg["eval_magnitudes"]:
        counts = {n: dict(tp=0, fp=0, fn=0, tn=0) for n in thresholds}
        for _ in range(draws):
            inj = {pd.Timestamp(x) for x in rng.choice(np.array(pool, dtype="datetime64[ns]"), k, replace=False)}
            x = s.copy()
            x.loc[list(inj)] *= 1 + mag
            res, _ = core.fit_stl(x, cfg)
            rem = res.loc[res["observed"].notna(), "remainder"].reindex(scored_idx)
            z = core.robust_z(rem, cfg).abs().reindex(pool)
            truth = pd.Series([m in inj for m in pool], index=pool)
            for name, thr in thresholds.items():
                flag, c = z > thr, counts[name]
                c["tp"] += int((flag & truth).sum()); c["fp"] += int((flag & ~truth).sum())
                c["fn"] += int((~flag & truth).sum()); c["tn"] += int((~flag & ~truth).sum())
        for name, c in counts.items():
            p = c["tp"] / (c["tp"] + c["fp"]) if (c["tp"] + c["fp"]) else np.nan
            r = c["tp"] / (c["tp"] + c["fn"]) if (c["tp"] + c["fn"]) else np.nan
            f1 = 2 * p * r / (p + r) if (p == p and r == r and (p + r) > 0) else np.nan
            far = c["fp"] / (c["fp"] + c["tn"]) if (c["fp"] + c["tn"]) else np.nan
            rows.append(dict(detector=cfg["detector"], magnitude_pct=int(round(mag * 100)), alert_rule=name,
                             threshold=thresholds[name], n_draws=draws, n_injected_per_draw=k,
                             precision=p, recall=r, f1=f1, false_alert_rate=far, **meta))
    return pd.DataFrame(rows)


def run_profile(kind: str, panel: pd.DataFrame, out_root: Path, dataset_version: str,
                run_eval: bool, draws: int, inputs: dict) -> dict:
    out = out_root / kind
    out.mkdir(parents=True, exist_ok=True)
    cfg = dict(core.CFG)
    cfg.update(detector=f"stl_robust_{kind}", dataset_version=dataset_version, eval_draws=draws)
    run_id = "stl_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    meta = dict(run_id=run_id, dataset_version=dataset_version, model_version=MODEL_VERSION)
    info = dict(meta, profile=kind, status="FAILED", message="", inputs={k: str(v) for k, v in inputs.items()})
    try:
        comb = ii.build_combined(panel, kind)
        comb["month"] = pd.to_datetime(comb["month"])
        comb = comb.set_index("month")
        values = pd.to_numeric(comb[f"{kind}_gwh"], errors="raise")
        if comb.index.duplicated().any():
            raise ValueError("duplicate months in combined series")
        if (values.dropna() <= 0).any():
            raise ValueError("non-positive values in combined series")
        s = values.dropna()
        res, n_gaps = core.fit_stl(s, cfg)
        obs = res[res["observed"].notna()]
        c = comb.reindex(obs.index)
        scored = ~c["value_status"].isin(NOT_SCORED)
        z = pd.Series(np.nan, index=obs.index)
        z[scored] = core.robust_z(obs["remainder"][scored], cfg)
        levels = pd.Series("not_evaluated", index=obs.index, dtype=object)
        levels[scored] = core.alert_levels(z[scored], cfg)
        alert = pd.Series(pd.NA, index=obs.index, dtype="object")
        alert[scored] = (levels[scored] != "none")
        status = "PARTIAL" if n_gaps else "SUCCEEDED"
        meta["status"] = status
        expected = obs["trend"] + obs["seasonal"]
        pct = (100 * obs["remainder"] / expected).where(expected != 0)

        table = pd.DataFrame({
            "month": obs.index.strftime("%Y-%m"), "country": "TUN", "detector": cfg["detector"],
            "actual_gwh": obs["observed"].values, "expected_stl_gwh": expected.values,
            "trend_gwh": obs["trend"].values, "seasonal_gwh": obs["seasonal"].values,
            "residual_gwh": obs["remainder"].values, "residual_pct": pct.values,
            "z_robust": z.values, "alert_level": levels.values, "alert_stl": alert.values,
            "direction": np.where(obs["remainder"] >= 0, "positive", "negative"),
            "value_status": c["value_status"].values, "quality_flag": c["quality_flag"].values,
            "source_reference": c["source"].values, "source_run_id": c["run_id"].values,
            "selected_source": c["selected_source"].values, "measurement_basis": c["measurement_basis"].values,
            "measurement_break": c["measurement_break"].values, "is_provisional": c["demand_provisional"].values,
            **meta,
        })
        ctx = panel.set_index("month").reindex(table["month"])
        ctx = ctx[[col for col in ctx.columns if col.startswith("m1_") or col == "production_minus_m1_generation_gwh"]].reset_index(drop=True)
        table = pd.concat([table[LEAD_COLUMNS], ctx], axis=1)
        table.round(4).to_csv(out / "detector_stl.csv", index=False)
        core.plot(res, levels[levels.isin(["medium", "strong"])], out / "stl_plot.png")

        lo, hi = (pd.Timestamp(x) for x in cfg["covid_window"])
        covid_flagged = [m.strftime("%Y-%m") for m in levels.index if lo <= m <= hi and levels[m] in ("medium", "strong")]
        sc = obs.loc[scored.values]
        qf = c["quality_flag"].fillna("").astype(str).str.strip()
        info.update(
            status=status, input_value_column=f"{kind}_gwh", n_months=int(len(obs)),
            first_month=obs.index.min().strftime("%Y-%m"), last_month=obs.index.max().strftime("%Y-%m"),
            n_gap_months_interpolated_for_fit_only=int(n_gaps),
            n_estimated_input_months=int((c["value_status"] == "estimated").sum()),
            n_corrected_unverified_input_months=int((c["value_status"] == "corrected_unverified").sum()),
            n_proxy_months=int((c["value_status"] == "proxy_generation_equivalent").sum()),
            measurement_break_months=[m.strftime("%Y-%m") for m in c.index[c["measurement_break"].fillna(False).astype(bool)]],
            source_counts={str(k): int(v) for k, v in c["selected_source"].value_counts().items()},
            n_quality_flagged_months=int((qf != "").sum()),
            m1_run_ids=sorted({str(r) for r in c["run_id"].dropna().unique() if str(r)}),
            alerts={k: int((levels == k).sum()) for k in ("strong", "medium", "none", "not_evaluated")},
            trend_strength=float(round(core.strength(sc["remainder"], sc["trend"]), 4)),
            seasonal_strength=float(round(core.strength(sc["remainder"], sc["seasonal"]), 4)),
            covid_window_covered=bool(((obs.index >= lo) & (obs.index <= hi)).any()), covid_months_flagged=covid_flagged,
            stl=dict(period=int(cfg["period"]), seasonal=int(cfg["seasonal"]), robust=bool(cfg["robust"]),
                     inner_iter=int(cfg["inner_iter"]), outer_iter=int(cfg["outer_iter"])),
            evaluation_draws=int(draws) if run_eval else 0,
        )
        perf_path = out / "detection_performance_stl.csv"
        if run_eval:
            evaluate_masked(s, scored, cfg, meta, draws).round(4).to_csv(perf_path, index=False)
        elif perf_path.exists():
            perf_path.unlink()
        (out / "run_info_stl.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        print(f"[{status}] {kind}: {len(obs)} months {info['first_month']} -> {info['last_month']} | alerts {info['alerts']}")
        return info
    except Exception as exc:                                     # noqa: BLE001 - recorded, re-raised below
        info.update(status="FAILED", message=f"{type(exc).__name__}: {exc}")
        (out / "run_info_stl.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        print(f"[FAILED] {kind}: {info['message']}", file=sys.stderr)
        raise


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="TEIP M2 - robust STL on integrated series (M1-fed)")
    ap.add_argument("--cleaned-dir", type=Path, required=True, help="folder with consumption/production_monthly_cleaned.csv")
    ap.add_argument("--master", type=Path, required=True, help="M1 master_monthly_tunisia.csv")
    ap.add_argument("--oos", type=Path, required=True, help="oos_residuals_tunisia.csv (month, actual_gwh, run_id); may be header-only")
    ap.add_argument("--out-dir", type=Path, default=HERE / "output")
    ap.add_argument("--dataset-version", default="unversioned")
    ap.add_argument("--profiles", nargs="+", choices=PROFILES, default=list(PROFILES))
    ap.add_argument("--no-eval", action="store_true")
    ap.add_argument("--eval-draws", type=int, default=100)
    a = ap.parse_args(argv)

    paths = dict(consumption=a.cleaned_dir / "consumption_monthly_cleaned.csv",
                 production=a.cleaned_dir / "production_monthly_cleaned.csv",
                 master=a.master, oos=a.oos)
    for name, p in paths.items():
        if not Path(p).exists():
            print(f"[FAILED] missing input '{name}': {p}", file=sys.stderr)
            return 2
    panel = ii.build_panel(paths)
    failed = False
    for kind in a.profiles:
        try:
            run_profile(kind, panel, a.out_dir, a.dataset_version, not a.no_eval, a.eval_draws, paths)
        except Exception:                                        # noqa: BLE001
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
