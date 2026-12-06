"""python scripts\build_climate_indices.py [start_date]   (default 1991-01-01)
Fetches Open-Meteo (+ NASA POWER cross-check) for 6 Tunisian locations, caching each
location's daily data in data/raw/climate/ so a re-run only fetches what is missing.
Open-Meteo is rate limited: a full first run takes ~5-8 minutes. The national index is
written ONLY if all locations are present (no silent re-weighting)."""
import json, sys
from pathlib import Path
from datetime import date
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import RAW_DIR, SCRAPED_DIR, acquisition_session, load_diagnostic_env
from src.acquisition.climate.open_meteo import fetch_open_meteo_historical
from src.acquisition.climate.nasa_power import fetch_nasa_power_daily
from src.feature_engineering.climate_indices import LOCATIONS, monthly_by_location, national_index, cross_check
from src.fetch.retry import retry_acquisition

load_diagnostic_env()
start = sys.argv[1] if len(sys.argv) > 1 else "1991-01-01"
end = date.today().isoformat()
out = SCRAPED_DIR; out.mkdir(parents=True, exist_ok=True)
raw = RAW_DIR / "climate"; raw.mkdir(parents=True, exist_ok=True)
res, complete = {}, True
session = None
for name, fn in (("open_meteo", fetch_open_meteo_historical), ("nasa_power", fetch_nasa_power_daily)):
    frames, missing = [], []
    for loc, (lat, lon, _) in LOCATIONS.items():
        cache = raw / f"{name}_{loc}_{start}.csv"
        if cache.exists():
            df = pd.read_csv(cache); print(f"{name:11s} {loc:7s} CACHED    {len(df):6d} days"); frames.append(df); continue
        if session is None:
            session = acquisition_session()
        r = retry_acquisition(fn, lat, lon, start, end, location=loc, session=session, attempts=2, wait=60)
        print(f"{name:11s} {loc:7s} {r.status.value:9s} {len(r.records):6d} days", r.error_message or "", *r.warnings[:1])
        if r.records:
            df = pd.DataFrame(r.records); df.to_csv(cache, index=False); frames.append(df)
        else:
            missing.append(loc)
    if missing:
        complete = False
        print(f"  !! {name}: missing {missing} - NOT writing its index. Wait a minute and re-run; finished locations are cached.")
        continue
    res[name] = national_index(monthly_by_location(pd.concat(frames)))
    res[name].to_csv(out / f"climate_monthly_index_{name}.csv", index=False)
if "open_meteo" in res:
    res["open_meteo"].to_csv(out / "climate_monthly_index.csv", index=False)
    print("wrote climate_monthly_index.csv:", len(res["open_meteo"]), "months; min locations/month =", int(res["open_meteo"].n_locations.min()))
if len(res) == 2:
    print("cross-check (use ONE source consistently; bias is expected):", json.dumps(cross_check(res["open_meteo"], res["nasa_power"])))
sys.exit(0 if complete else 1)
