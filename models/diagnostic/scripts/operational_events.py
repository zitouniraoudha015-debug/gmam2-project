r"""Operational events workflow.
    python scripts\operational_events.py worksheet   -> data/processed/operational_worksheet.csv  (open in Excel)
    python scripts\operational_events.py import      -> merges reviewed rows into data/reference/operational_events.csv
In the worksheet, for each real event set: keep_y_n=y, category (plant_outage|grid_incident|fuel_gas_supply|maintenance|
tariff_subsidy|import_export|other), series_affected (consommation|production|both) if different from the episode's,
date_start (and date_end), and official_source_name / official_source_url (STEG, Ministry, ONE, Med-TSO...).
A row WITHOUT an official URL is stored as UNVERIFIED (shown, but never changes the evidence level)."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import OPERATIONAL_CSV, RAW_DIR, SCRAPED_DIR
from src.event_analysis.operational_events import (COLUMNS, build_worksheet, load_operational_events,
                                                    worksheet_to_events)
P = SCRAPED_DIR; WS = P / "operational_worksheet.csv"
cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "worksheet":
    eps = pd.read_csv(P / "anomaly_episodes.csv", parse_dates=["start", "end", "window_start", "window_end"]).set_index("episode_id", drop=False)
    evid = pd.read_csv(P / "attribution_episodes.csv")
    w = build_worksheet(eps, evid, RAW_DIR / "news" / "articles.jsonl")
    w.to_csv(WS, index=False, encoding="utf-8-sig")
    print(f"{WS}: {w[w.kind == 'news_candidate'].shape[0]} candidate headlines for {w.episode_id.nunique()} episodes")
elif cmd == "import":
    ws = pd.read_csv(WS, dtype=str, keep_default_na=False)
    new = worksheet_to_events(ws)
    old = pd.read_csv(OPERATIONAL_CSV, dtype=str, keep_default_na=False) if OPERATIONAL_CSV.exists() else pd.DataFrame(columns=COLUMNS)
    allv = pd.concat([old, new[COLUMNS]], ignore_index=True).drop_duplicates(["date_start", "title"], keep="last")
    OPERATIONAL_CSV.parent.mkdir(parents=True, exist_ok=True)
    allv.to_csv(OPERATIONAL_CSV, index=False, encoding="utf-8")
    ev = load_operational_events(OPERATIONAL_CSV)          # validates categories / dates / series
    print(f"{len(ev)} operational events on record, {int(ev.verified.sum())} verified")
else:
    sys.exit(__doc__)
