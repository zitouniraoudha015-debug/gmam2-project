"""Run M2 diagnosis using existing local evidence unless a refresh is requested."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import (
    ANOMALY_CSV, DIAGNOSTIC_ROOT, INTERIM_DIR, NEWS_DIR, POLICY_CSV, RAW_DIR,
    REPORTS_DIR, SCRAPED_DIR, STL_ROOT, TEIP_ROOT, load_diagnostic_env, stl_files,
)
from src.event_analysis.anomaly_windows import load_anomaly_list
from src.event_analysis.policy_events import load_policy_events
from src.feature_engineering.economic_indices import attach_annual

ANOMALY_COLUMNS = {
    "type_serie", "month", "final_status", "stl_z", "z_robust_value",
    "priority_level", "flagging_detectors",
}


def run_script(name: str, *args: str | Path, env: dict[str, str]) -> None:
    subprocess.run(
        [sys.executable, str(DIAGNOSTIC_ROOT / "scripts" / name), *map(str, args)],
        cwd=DIAGNOSTIC_ROOT,
        env=env,
        check=True,
    )


def input_hashes(paths: list[Path]) -> dict[str, str]:
    return {path.relative_to(TEIP_ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths}


def run(args) -> None:
    baselines = stl_files(STL_ROOT)
    inputs = [ANOMALY_CSV, *baselines.values(), POLICY_CSV]
    hashes = input_hashes(inputs)
    columns = set(pd.read_csv(ANOMALY_CSV, nrows=0).columns)
    if missing := ANOMALY_COLUMNS - columns:
        raise ValueError(f"Fusion CSV is missing columns: {sorted(missing)}")
    anomalies = load_anomaly_list(ANOMALY_CSV)
    if unknown := set(anomalies.type_serie) - set(baselines):
        raise ValueError(f"Unrecognized M2 series: {unknown}")
    for series, baseline in baselines.items():
        months = pd.PeriodIndex(pd.read_csv(baseline, usecols=["month"]).month, freq="M")
        flagged_months = anomalies.loc[anomalies.type_serie == series, "month"].dt.to_period("M")
        if months.empty or months.hasnans or months.has_duplicates or not flagged_months.isin(months).all():
            raise ValueError(f"Invalid or incomplete monthly baseline: {baseline}")
    load_policy_events(POLICY_CSV)

    run_dir = REPORTS_DIR / "runs" / uuid4().hex
    run_dir.mkdir(parents=True)
    try:
        write_run(args, anomalies, run_dir, hashes, inputs)
    except BaseException:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise


def write_run(args, anomalies, run_dir, hashes, inputs) -> None:
    env = dict(os.environ, TEIP_DIAGNOSTIC_REPORT_DIR=str(run_dir), PYTHONUTF8="1")
    output = run_dir / "episodes.csv"
    if anomalies.empty:
        output.write_text("episode_id,series,start,end,severity_tier,evidence_level\n", encoding="utf-8")
        for name in ("episode_influence_report.md", "anomaly_attribution_report.md"):
            (run_dir / name).write_text("# M2 diagnosis\n\nNo anomalous months in this M2 run.\n", encoding="utf-8")
        episode_count = 0
    else:
        run_script("build_anomaly_windows.py", ANOMALY_CSV, env=env)
        episodes = pd.read_csv(SCRAPED_DIR / "anomaly_episodes.csv", parse_dates=["start", "window_start"])
        if (annual := SCRAPED_DIR / "economic_annual.csv").is_file():
            attach_annual(episodes, pd.read_csv(annual)).to_csv(
                SCRAPED_DIR / "economic_episode_context.csv", index=False)
        elif (context := SCRAPED_DIR / "economic_episode_context.csv").exists():
            context.unlink()
        refresh = ["--refresh-institutional"] if args.refresh_institutional else []
        run_script("build_attribution.py", ANOMALY_CSV, STL_ROOT, *refresh, env=env)
        run_script("attribution_sensitivity.py", ANOMALY_CSV, STL_ROOT, env=env)
        run_script("build_report.py", env=env)
        if args.refresh_news:
            run_script("scrape_news.py", "--sources", args.refresh_news,
                       "--max-episodes", str(args.max_news_episodes), env=env)
            if (NEWS_DIR / "articles.jsonl").is_file():
                run_script("rebuild_evidence.py", env=env)
        run_script("build_episode_report.py", "--embedder", args.embedder, "--top-k", str(args.top_k), env=env)
        episode_count = len(episodes)

    if hashes != input_hashes(inputs):
        raise RuntimeError("M2 inputs or policy events changed during diagnosis. Run after M2 finishes.")
    manifest = {
        "status": "SUCCESS",
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "flagged_months": len(anomalies),
        "episode_count": episode_count,
        "input_sha256": hashes,
        "coverage": {
            "raw_news_present": (NEWS_DIR / "articles.jsonl").is_file(),
            "evidence_index_present": (INTERIM_DIR / "evidence_store.jsonl").is_file(),
            "raw_acled_present": (RAW_DIR / "acled_tunisia.csv").is_file(),
        },
        "artifacts": {
            name: (run_dir / name).relative_to(REPORTS_DIR).as_posix()
            for name in ("episodes.csv", "episode_influence_report.md", "anomaly_attribution_report.md")
        },
    }
    tmp = REPORTS_DIR / "latest.json.tmp"
    tmp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    tmp.replace(REPORTS_DIR / "latest.json")
    print(f"Published {episode_count} episodes to {REPORTS_DIR / 'latest.json'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embedder", choices=["hash", "qwen"], default="hash")
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--refresh-news", choices=["gnews", "mediacloud", "gnews,mediacloud"])
    parser.add_argument("--max-news-episodes", type=int, default=0)
    parser.add_argument("--refresh-institutional", action="store_true")
    args = parser.parse_args()
    if args.top_k < 1 or args.max_news_episodes < 0:
        parser.error("Use a positive --top-k and a nonnegative --max-news-episodes.")

    load_diagnostic_env()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    lock = REPORTS_DIR / ".diagnostic.lock"
    try:
        with lock.open("x", encoding="utf-8") as handle:
            handle.write(str(os.getpid()))
    except FileExistsError:
        sys.exit(f"A diagnostic run owns {lock}. If an interrupted process left it, verify its PID before removing it.")
    try:
        run(args)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()
