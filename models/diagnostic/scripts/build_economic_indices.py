"""python scripts\build_economic_indices.py [pink_sheet_xlsx_path_or_url]
Live (needs FRED_API_KEY in .env; EIA key optional). Writes
  data/processed/economic_monthly_index.csv   (monthly market series)
  data/processed/economic_annual.csv          (annual macro, NOT forward-filled)
and, if data/processed/anomaly_episodes.csv exists, economic_episode_context.csv"""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR, acquisition_session, load_diagnostic_env
from src.acquisition.economic.fred import fetch_fred
from src.acquisition.economic.world_bank import fetch_world_bank
from src.acquisition.economic.imf_sdmx import fetch_imf
from src.acquisition.energy_markets.world_bank_pink_sheet import fetch_pink_sheet, parse_pink_sheet_workbook
from src.fetch.retry import retry_acquisition
from src.feature_engineering.economic_indices import to_monthly, market_index, annual_table, attach_annual

load_diagnostic_env()
session = acquisition_session()
out = SCRAPED_DIR; out.mkdir(parents=True, exist_ok=True)
def show(tag, r): print(f"{tag:28s} {r.status.value:11s} {len(r.records):6d} rows", r.error_message or "", *r.warnings[:1])

monthly = {}
r = retry_acquisition(fetch_fred, "DCOILBRENTEU", start_date="2005-01-01", session=session); show("FRED Brent (daily)", r)
if r.records: monthly["brent_usd"] = to_monthly(r.records)
if len(sys.argv) > 1:
    arg = sys.argv[1]
    # accept either a downloaded .xlsx file (recommended) or a direct download URL
    r = parse_pink_sheet_workbook(Path(arg).read_bytes()) if Path(arg).is_file() else fetch_pink_sheet(arg, session=session); show("Pink Sheet", r)
    for com, name in (("natural_gas_europe", "gas_europe_usd"), ("coal_australian", "coal_aus_usd")):
        recs = [x for x in r.records if x["commodity"] == com]
        if recs: monthly[name] = to_monthly(recs)
else:
    print("Pink Sheet skipped (pass the downloaded Pink Sheet .xlsx path, e.g. data\\raw\\pink_sheet.xlsx)")
if monthly:
    mi = market_index(monthly); mi.to_csv(out / "economic_monthly_index.csv", index=False)
    print("wrote economic_monthly_index.csv:", len(mi), "months,", mi.shape[1] - 1, "columns")

annual = {}
for key in ("gdp_growth_annual_pct", "inflation_cpi_annual_pct", "unemployment_pct"):
    r = retry_acquisition(fetch_world_bank, key, start_year=2005, session=session); show(f"WorldBank {key}", r); annual[f"wb_{key}"] = r.records
for key in ("gdp_growth_annual_pct", "inflation_avg_cpi_pct", "current_account_balance_pct_gdp"):
    r = retry_acquisition(fetch_imf, key, session=session); show(f"IMF {key}", r); annual[f"imf_{key}"] = r.records
at = annual_table(annual); at.to_csv(out / "economic_annual.csv", index=False)
print("wrote economic_annual.csv:", len(at), "years; projections flagged from", at.loc[at.is_projection, "year"].min() if at.is_projection.any() else "n/a")
ep = out / "anomaly_episodes.csv"
if ep.exists():
    e = pd.read_csv(ep, parse_dates=["start", "window_start"])
    c = attach_annual(e, at); c.to_csv(out / "economic_episode_context.csv", index=False)
    print("wrote economic_episode_context.csv:", len(c), "episodes; with projection years:", int(c.macro_uses_projection.sum()))