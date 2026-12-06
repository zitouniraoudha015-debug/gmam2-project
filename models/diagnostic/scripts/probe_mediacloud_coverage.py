r"""Media Cloud coverage by year for the Tunisia - National collection.
    python scripts\probe_mediacloud_coverage.py
Writes data/processed/mediacloud_coverage_by_year.csv and prints a table.
'topical' = energy / utilities / unrest vocabulary in French, Arabic, English."""
import os, sys, time
from datetime import date
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR, load_diagnostic_env
load_diagnostic_env()
import mediacloud.api as mca

COLLECTION = [34412348]                      # Tunisia - National (found by the earlier probe)
TOPICAL = ('(électricité OR STEG OR "coupure de courant" OR "coupures de courant" OR énergie OR gaz OR carburant '
           'OR pénurie OR grève OR manifestation OR "prix du pétrole" OR canicule OR "vague de chaleur" '
           'OR كهرباء OR الستاغ OR انقطاع OR إضراب OR احتجاجات OR electricity OR blackout OR strike OR protest)')
key = os.environ.get("MEDIACLOUD_API_KEY", "").strip() or sys.exit("MEDIACLOUD_API_KEY missing")
Search = getattr(mca, "SearchApi", None) or getattr(mca, "SearchAPI")
s = Search(key)
rows = []
for y in range(2008, date.today().year + 1):
    a, b = date(y, 1, 1), date(y, 12, 31) if y < date.today().year else date.today()
    try:
        c = s.story_count("*", a, b, collection_ids=COLLECTION)
        t = s.story_count(TOPICAL, a, b, collection_ids=COLLECTION)
        rows.append({"year": y, "all_stories": c.get("total", c.get("relevant")), "topical_stories": t.get("relevant")})
    except Exception as e:
        rows.append({"year": y, "all_stories": None, "topical_stories": None, "error": f"{type(e).__name__}: {str(e)[:80]}"})
    print(rows[-1]); time.sleep(1)
df = pd.DataFrame(rows)
SCRAPED_DIR.mkdir(parents=True, exist_ok=True)
df.to_csv(SCRAPED_DIR / "mediacloud_coverage_by_year.csv", index=False)
print("\nwrote data/processed/mediacloud_coverage_by_year.csv")
