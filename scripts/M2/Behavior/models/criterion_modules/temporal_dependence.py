#!/usr/bin/env python3
"""Module 07 - temporal dependence of electricity consumption.

Uses the common robust STL implementation in stl_core.py. Computes ACF/PACF,
lag-1/lag-12 correlations and Ljung-Box tests on observed raw consumption and
STL residuals. Monthly chronology is never compressed by dropping missing months.

Usage:
  python models/criterion_modules/temporal_dependence.py
  python models/criterion_modules/temporal_dependence.py --run-id RUN_ID
  python models/criterion_modules/temporal_dependence.py --self-test
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_MODELS = str(Path(__file__).resolve().parents[1])
if _MODELS not in sys.path:
    sys.path.insert(0, _MODELS)

from feature_base import find_run, read_manifest  # noqa: E402
from ingest_validate import StageFailure, json_default, load_config, now_utc, resolve  # noqa: E402
from stl_core import decompose, read_features, run_names, settings_fingerprint, stl_settings  # noqa: E402

STAGE = "07_temporal_dependence"
DEFAULTS = dict(
    primary_run="main_full",
    run_modes=["full", "masked"],
    include_sensitivity_series=True,
    max_lag=24,
    pacf_method="ywm",
    ljung_box_lags=[12, 24],
    min_corr_pairs=24,
    periodogram_enabled=True,
)


def module_settings(cfg):
    s = dict(DEFAULTS)
    if (cfg.get("covid") or {}).get("run_modes"):
        s["run_modes"] = cfg["covid"]["run_modes"]
    sens = (cfg.get("quality") or {}).get("sensitivity_run") or {}
    if "enabled" in sens:
        s["include_sensitivity_series"] = bool(sens["enabled"])
    s.update(cfg.get("temporal_dependence") or {})
    return s


def _contiguous_segments(series):
    """Return finite contiguous runs without joining across missing calendar months."""
    x = pd.Series(series, dtype=float)
    valid = x.notna().to_numpy()
    groups = []
    start = None
    for i, ok in enumerate(valid):
        if ok and start is None: start = i
        if start is not None and (not ok or i == len(valid)-1):
            end = i if ok and i == len(valid)-1 else i-1
            if end >= start: groups.append(x.iloc[start:end+1].to_numpy())
            start = None
    return groups


def _acf_pacf(series, max_lag, pacf_method, min_pairs):
    from statsmodels.tsa.stattools import acf, pacf
    x = pd.Series(series, dtype=float)
    segments = _contiguous_segments(x)
    n = int(x.notna().sum())
    max_segment = max((len(z) for z in segments), default=0)
    lag = min(max_lag, max_segment - 1)
    if n < min_pairs or lag < 1:
        return pd.DataFrame(columns=["lag", "acf", "acf_ci_low", "acf_ci_high",
                                     "pacf", "pacf_ci_low", "pacf_ci_high"]), {
            "status": "INSUFFICIENT_CONTIGUOUS_DATA", "n_observed": n,
            "longest_contiguous_segment": max_segment}
    # Statsmodels ACF/PACF assumes a contiguous sequence. Use the longest valid
    # segment, and disclose its size; never concatenate separated segments.
    z = max(segments, key=len)
    lag = min(lag, max(1, len(z)//2 - 1))
    if lag < 1:
        return pd.DataFrame(), {"status": "INSUFFICIENT_CONTIGUOUS_DATA",
                                "n_observed": n, "longest_contiguous_segment": max_segment}
    a, aci = acf(z, nlags=lag, alpha=0.05, fft=False, missing="raise")
    p, pci = pacf(z, nlags=lag, alpha=0.05, method=pacf_method)
    # statsmodels intervals are centered on the estimated correlation.
    d = pd.DataFrame({"lag": np.arange(lag+1), "acf": a,
                      "acf_ci_low": aci[:, 0], "acf_ci_high": aci[:, 1],
                      "pacf": p, "pacf_ci_low": pci[:, 0], "pacf_ci_high": pci[:, 1]})
    return d, {"status": "OK", "n_observed": n, "n_used_longest_segment": int(len(z)),
               "longest_contiguous_segment": max_segment, "max_lag_used": int(lag)}


def _ljung_box(series, lags, min_pairs):
    from statsmodels.stats.diagnostic import acorr_ljungbox
    segments = _contiguous_segments(series)
    z = max(segments, key=len) if segments else np.array([])
    if len(z) < max(min_pairs, max(lags)+2):
        return {"status": "INSUFFICIENT_CONTIGUOUS_DATA", "n_used": int(len(z)),
                "required": int(max(min_pairs, max(lags)+2))}
    result = acorr_ljungbox(z, lags=lags, return_df=True)
    return {"status": "OK", "n_used": int(len(z)), "tests": [
        {"lag": int(i), "lb_stat": float(row["lb_stat"]), "pvalue": float(row["lb_pvalue"])}
        for i, row in result.iterrows()]}


def _lag_corr(series, lag):
    x = pd.Series(series, dtype=float)
    pair = pd.concat([x, x.shift(lag)], axis=1).dropna()
    return {"correlation": float(pair.iloc[:, 0].corr(pair.iloc[:, 1])) if len(pair) >= 3 else None,
            "n_pairs": int(len(pair))}


def _periodogram(series):
    from scipy.signal import periodogram
    segments = _contiguous_segments(series)
    z = max(segments, key=len) if segments else np.array([])
    if len(z) < 24:
        return {"status": "INSUFFICIENT_CONTIGUOUS_DATA", "n_used": int(len(z))}
    f, p = periodogram(z - np.mean(z), fs=12.0, detrend="linear", scaling="spectrum")
    # Frequencies are cycles/year because fs=12 samples/month.
    keep = f > 0
    top = np.argsort(p[keep])[-5:][::-1]
    ff, pp = f[keep][top], p[keep][top]
    return {"status": "OK", "n_used": int(len(z)),
            "top_frequencies_cycles_per_year": [float(v) for v in ff],
            "top_periods_months": [float(12.0/v) for v in ff],
            "top_spectral_power": [float(v) for v in pp]}


def diagnostics(comp, S):
    raw = comp["observed_per_day"].where(comp["resid_valid"])
    resid = comp["resid"].where(comp["resid_valid"])
    raw_acf, raw_status = _acf_pacf(raw, S["max_lag"], S["pacf_method"], S["min_corr_pairs"])
    res_acf, res_status = _acf_pacf(resid, S["max_lag"], S["pacf_method"], S["min_corr_pairs"])
    return {
        "raw": {"lag_1": _lag_corr(raw, 1), "lag_12": _lag_corr(raw, 12),
                "acf_status": raw_status, "ljung_box": _ljung_box(raw, S["ljung_box_lags"], S["min_corr_pairs"]),
                "periodogram": _periodogram(raw) if S["periodogram_enabled"] else {"status": "DISABLED"}},
        "residual": {"lag_1": _lag_corr(resid, 1), "lag_12": _lag_corr(resid, 12),
                     "acf_status": res_status, "ljung_box": _ljung_box(resid, S["ljung_box_lags"], S["min_corr_pairs"]),
                     "periodogram": _periodogram(resid) if S["periodogram_enabled"] else {"status": "DISABLED"}},
    }, raw_acf, res_acf


def _plot(all_diag, primary, figs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    raw, resid = all_diag[primary]["raw_acf"], all_diag[primary]["resid_acf"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, d, title in ((axes[0], raw, "Raw consumption"), (axes[1], resid, "STL residuals")):
        if d.empty:
            ax.text(0.5, 0.5, "Insufficient contiguous observations", ha="center", va="center")
        else:
            z = d[d["lag"] > 0]
            ax.vlines(z["lag"], 0, z["acf"])
            ax.axhline(0, color="black", lw=0.7)
            ax.fill_between(z["lag"], z["acf_ci_low"], z["acf_ci_high"], alpha=0.15)
            ax.set_xlim(0, max(z["lag"])+1)
        ax.set_title(title); ax.set_xlabel("Lag (months)"); ax.set_ylabel("ACF")
    fig.suptitle(f"Raw vs STL-residual autocorrelation — {primary}")
    fig.tight_layout(); fig.savefig(figs / "temporal_dependence_acf_comparison.png", dpi=150); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, d, title in ((axes[0], raw, "Raw consumption PACF"), (axes[1], resid, "STL residual PACF")):
        if d.empty:
            ax.text(0.5, 0.5, "Insufficient contiguous observations", ha="center", va="center")
        else:
            z = d[d["lag"] > 0]
            ax.vlines(z["lag"], 0, z["pacf"])
            ax.axhline(0, color="black", lw=0.7)
            ax.fill_between(z["lag"], z["pacf_ci_low"], z["pacf_ci_high"], alpha=0.15)
            ax.set_xlim(0, max(z["lag"])+1)
        ax.set_title(title); ax.set_xlabel("Lag (months)"); ax.set_ylabel("PACF")
    fig.tight_layout(); fig.savefig(figs / "temporal_dependence_pacf_comparison.png", dpi=150); plt.close(fig)


def run(config_path, run_id=None):
    started = now_utc()
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    try:
        cfg, root, _ = load_config(config_path)
        run_dir = find_run(resolve(root, cfg["run"]["output_root"]), run_id)
        manifest_path, manifest = read_manifest(run_dir, cfg)
        if manifest.get("stages", {}).get("02_feature_base", {}).get("status") != "SUCCEEDED":
            raise StageFailure("Stage 02 has not succeeded for this run: run feature_base.py first")
        rep["run_id"] = run_dir.name
        feat = read_features(run_dir / "features" / "feature_base.csv")
        S = module_settings(cfg)
        if S["max_lag"] < 1 or S["max_lag"] > 24:
            raise StageFailure("max_lag must be between 1 and 24 months")
        if not S["ljung_box_lags"] or any(int(x) < 1 for x in S["ljung_box_lags"]):
            raise StageFailure("ljung_box_lags must contain positive integers")
        settings = stl_settings(min_months=cfg.get("audit", {}).get("min_months", 36))
        fingerprint = settings_fingerprint(settings)
        runs = run_names(S["run_modes"], S["include_sensitivity_series"])
        primary = S["primary_run"]
        if primary not in runs:
            raise StageFailure(f"primary_run '{primary}' is not one of {runs}")

        comps, all_diag, summary, acf_rows = {}, {}, {}, []
        for name in runs:
            comp, n_gaps = decompose(feat, name, settings)
            d, raw_acf, resid_acf = diagnostics(comp, S)
            comps[name] = comp
            all_diag[name] = {"raw_acf": raw_acf, "resid_acf": resid_acf}
            summary[name] = d
            summary[name]["n_months"] = int(len(comp))
            summary[name]["n_observed"] = int(comp["resid_valid"].sum())
            summary[name]["n_interpolated_for_fit"] = int(n_gaps)
            for kind, frame in (("raw", raw_acf), ("residual", resid_acf)):
                if not frame.empty:
                    f = frame.copy(); f.insert(0, "series_type", kind); f.insert(0, "run", name)
                    f["stl_settings_id"] = fingerprint; acf_rows.append(f)
            if n_gaps:
                rep["warnings"].append(f"{name}: {n_gaps} missing/masked month(s) interpolated for STL only")
            if len(comp) and comp["trend"].isna().any():
                rep["warnings"].append(f"{name}: months outside STL fit span are not included in diagnostics")

        feats = run_dir / "features"; figs = run_dir / "figures"; mets = run_dir / "metrics"
        for d in (feats, figs, mets): d.mkdir(parents=True, exist_ok=True)
        pd.concat(acf_rows, ignore_index=True).to_csv(feats / "temporal_dependence_acf_pacf.csv", index=False)
        component_rows = []
        for name, comp in comps.items():
            z = comp[["observed_per_day", "trend", "seasonal", "resid", "resid_valid"]].copy()
            z.insert(0, "run", name); z["stl_settings_id"] = fingerprint
            component_rows.append(z.reset_index(names="month"))
        cdf = pd.concat(component_rows, ignore_index=True)
        cdf["month"] = pd.to_datetime(cdf["month"]).dt.strftime("%Y-%m-%d")
        cdf.to_csv(feats / "temporal_dependence_components.csv", index=False)
        _plot(all_diag, primary, figs)
        outputs = [str(feats / "temporal_dependence_acf_pacf.csv"),
                   str(feats / "temporal_dependence_components.csv")] + [
                   str(p) for p in sorted(figs.glob("temporal_dependence_*.png"))]
        rep.update(status="SUCCEEDED", primary_run=primary, runs=summary,
                   settings_used={"module": S, "stl": settings, "stl_settings_id": fingerprint},
                   methodology={
                       "missing_months": "Never drop and concatenate separated months; ACF/PACF and Ljung-Box use the longest contiguous observed segment and report its length.",
                       "raw_series": "Observed consumption values on valid STL months; includes trend and seasonal structure.",
                       "residual_series": "STL remainder on resid_valid months only.",
                       "confidence_intervals": "Statsmodels 95% intervals; descriptive, approximate intervals.",
                       "interpretation": "Raw autocorrelation can be induced by trend/seasonality; residual diagnostics are used to assess remaining dependence.",
                       "warning": "Full-sample STL residual diagnostics are retrospective, not leakage-safe forecasts."
                   }, outputs=outputs)
    except StageFailure as exc:
        if str(exc): rep["errors"].append(str(exc))
    except Exception as exc:
        rep["errors"].append(f"{type(exc).__name__}: {exc}")
    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:
        print_summary(rep); return 1
    (run_dir / "metrics").mkdir(exist_ok=True)
    metrics_path = run_dir / "metrics" / "temporal_dependence.json"
    metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    if manifest is not None:
        manifest.setdefault("stages", {})[STAGE] = {
            "status": rep["status"], "started_at": started, "finished_at": rep["finished_at"],
            "warnings": rep["warnings"], "errors": rep["errors"],
            "stl_settings_id": rep.get("settings_used", {}).get("stl_settings_id"),
            "outputs": rep.get("outputs", []) + [str(metrics_path)]}
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default), encoding="utf-8")
    print_summary(rep)
    return 0 if rep["status"] == "SUCCEEDED" else 1


def synthetic_self_test():
    from stl_core import components
    idx = pd.date_range("2008-01-01", periods=180, freq="MS")
    t = np.arange(len(idx))
    y = 100 + 0.2*t + 9*np.sin(2*np.pi*t/12) + 2*np.sin(2*np.pi*t/4)
    x = pd.Series(y, index=idx, name="synthetic")
    x.iloc[65:68] = np.nan
    comp, gaps = components(x, stl_settings())
    S = dict(DEFAULTS)
    result, raw, resid = diagnostics(comp, S)
    assert gaps == 3 and not comp["resid_valid"].iloc[65:68].any()
    assert result["raw"]["lag_12"]["n_pairs"] > 100
    assert result["residual"]["acf_status"]["status"] == "OK"
    assert result["residual"]["ljung_box"]["status"] == "OK"
    assert raw.loc[raw["lag"] == 12, "acf"].notna().all()
    print("Module 07 synthetic self-test: PASS")
    return 0


def print_summary(rep):
    print(f"\nMODULE 07 - {rep['status']}")
    if rep.get("run_id"): print(f"Run: {rep['run_id']} | primary: {rep.get('primary_run')}")
    for k, v in rep.get("runs", {}).items():
        print(f"  {k:20s} n={v['n_observed']:4d} raw lag-1={v['raw']['lag_1']['correlation']}")
    for e in rep.get("errors", []): print("ERROR:", e)
    for w in rep.get("warnings", []): print("WARNING:", w)


def main():
    ap = argparse.ArgumentParser(description="Module 07: temporal dependence analysis")
    ap.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / "config.yaml"))
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    sys.exit(synthetic_self_test() if a.self_test else run(a.config, a.run_id))


if __name__ == "__main__":
    main()
