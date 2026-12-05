r"""Live probe of the geopolitical news sources -- answers "what can each one really
give us for PAST anomaly months?"  Run from TEI/ with the venv active:

    pip install mediacloud
    python scripts\probe_geo_sources.py

Prints facts only (counts, shapes, errors). No keys are printed. Takes ~2 minutes
because GDELT is paced (and waits a minute after a 429)."""
import os, sys, time, json
from datetime import date
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
load_dotenv()

GDELT = "https://api.gdeltproject.org/api/v2/doc/doc"
PAST = ("20190701000000", "20190731235959")          # month of a confirmed M2 anomaly (PROD-2019-07)
RECENT_DAYS = "1m"
SKIP_GDELT = "--skip-gdelt" in sys.argv


def gdelt(params, label):
    for attempt in range(3):
        time.sleep(6)                                   # GDELT asks for ~1 request / 5 s
        try:
            r = requests.get(GDELT, params=params, timeout=45)
        except requests.RequestException as e:
            print(f"  [{label}] request error: {e}"); continue
        if r.status_code == 429:
            print(f"  [{label}] 429 - waiting 60 s"); time.sleep(60); continue
        if r.status_code != 200:
            print(f"  [{label}] HTTP {r.status_code}: {r.text[:150]}"); return None
        try:
            return r.json()
        except ValueError:
            print(f"  [{label}] not JSON: {r.text[:150]!r}"); return None
    print(f"  [{label}] gave up after 3 attempts"); return None


if SKIP_GDELT:
    print("(GDELT sections skipped)")
else:
  print("== 1. GDELT article list, PAST month (2019-07)")
  j = gdelt({"query": "Tunisia", "mode": "artlist", "format": "json", "maxrecords": 25,
             "startdatetime": PAST[0], "enddatetime": PAST[1]}, "artlist-past")
  if j is not None:
      arts = j.get("articles", [])
      print(f"  articles returned: {len(arts)}", "| dates:", sorted({a.get('seendate','')[:6] for a in arts})[:5])

  print("== 2. GDELT article list, RECENT (last month)")
  j = gdelt({"query": "Tunisia", "mode": "artlist", "format": "json", "maxrecords": 25,
             "timespan": RECENT_DAYS}, "artlist-recent")
  if j is not None:
      arts = j.get("articles", []); print(f"  articles returned: {len(arts)}")
      for a in arts[:3]: print("   -", (a.get("title") or "")[:90], "|", a.get("domain"))

  print("== 3. GDELT coverage-volume TIMELINE, 2019 (monthly attention index candidate)")
  j = gdelt({"query": "Tunisia", "mode": "timelinevolraw", "format": "json",
             "startdatetime": "20190101000000", "enddatetime": "20191231235959"}, "timeline")
  if j is not None:
      pts = (j.get("timeline") or [{}])[0].get("data", [])
      print(f"  timeline points: {len(pts)}", "| first:", pts[0] if pts else None)

print("== 4. Media Cloud")
key = os.environ.get("MEDIACLOUD_API_KEY", "").strip()
if not key:
    print("  MEDIACLOUD_API_KEY missing")
else:
    try:
        import mediacloud.api as mca
        Search = getattr(mca, "SearchApi", None) or getattr(mca, "SearchAPI")
        Directory = getattr(mca, "DirectoryApi", None) or getattr(mca, "DirectoryAPI")
        d = Directory(key)
        res = d.collection_list(name="Tunisia")
        rows = res.get("results", []) if isinstance(res, dict) else res
        print(f"  collections matching 'Tunisia': {len(rows)}")
        for c in rows[:6]: print("   -", c.get("id"), c.get("name"))
        if rows:
            ids = [rows[0]["id"]]
            s = Search(key)
            q = "(Tunisie OR Tunisia OR تونس)"
            for tag, a, b in (("2019-07", date(2019, 7, 1), date(2019, 7, 31)), ("2012-02", date(2012, 2, 1), date(2012, 2, 29))):
                try:
                    cnt = s.story_count(q, a, b, collection_ids=ids)
                    print(f"  story_count {tag} in collection {ids[0]}: {cnt}")
                except Exception as e:
                    print(f"  story_count {tag} error: {type(e).__name__}: {str(e)[:160]}")
            try:
                page, _tok = s.story_list(q, date(2019, 7, 1), date(2019, 7, 31), collection_ids=ids)
                print(f"  sample stories: {len(page)}; fields: {sorted(page[0].keys())[:10] if page else None}")
                for st in page[:3]: print("   -", (st.get("title") or "")[:90], "|", st.get("media_name"), "|", st.get("language"))
            except Exception as e:
                print(f"  story_list error: {type(e).__name__}: {str(e)[:160]}")
    except Exception as e:
        print(f"  Media Cloud probe failed: {type(e).__name__}: {str(e)[:200]}")