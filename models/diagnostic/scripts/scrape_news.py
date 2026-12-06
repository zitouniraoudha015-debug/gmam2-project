r"""python scripts\scrape_news.py [--sources gnews,mediacloud] [--max-episodes N]
Reads data/processed/news_check_queue.csv, queries each episode window and appends
candidate articles (title/url/date only, UNVERIFIED); Media Cloud runs in fr, ar and en to data/raw/news/articles.jsonl.
Resumable: (episode, language, source) combinations already done are skipped.
NOTE: GDELT DOC 2.0 only searches roughly the last 3 months, so it is not used for
historical anomaly windows. Media Cloud and Google News RSS accept date ranges."""
import argparse, hashlib, json, os, sys, time
from datetime import date
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import NEWS_DIR, SCRAPED_DIR, acquisition_session, load_diagnostic_env
load_diagnostic_env()
from src.fetch.rate_limiter import DomainRateLimiter
from src.fetch.retry import retry_acquisition
from src.news_intelligence.collection.windows import month_chunks
from src.news_intelligence.discovery.google_news_rss import discover_google_news_rss

ap = argparse.ArgumentParser(); ap.add_argument("--sources", default="gnews,mediacloud")
ap.add_argument("--max-episodes", type=int, default=0); a = ap.parse_args()
OUT = NEWS_DIR; OUT.mkdir(parents=True, exist_ok=True)
STORE, DONE = OUT / "articles.jsonl", OUT / "done.jsonl"
done = {tuple(json.loads(l)["key"]) for l in DONE.read_text(encoding="utf-8").splitlines()} if DONE.exists() else set()
q = pd.read_csv(SCRAPED_DIR / "news_check_queue.csv", parse_dates=["window_start", "window_end"])
if a.max_episodes: q = q[q.episode_id.isin(q.episode_id.unique()[:a.max_episodes])]
if q.empty:
    print("No news queries queued.")
    sys.exit(0)

session = acquisition_session()
failures = 0
lim = DomainRateLimiter()
MC = None
if "mediacloud" in a.sources:
    import mediacloud.api as mca
    key = os.environ.get("MEDIACLOUD_API_KEY", "").strip() or sys.exit("MEDIACLOUD_API_KEY missing")
    MC = (getattr(mca, "SearchApi", None) or getattr(mca, "SearchAPI"))(key)

seen = set()
if STORE.exists():
    for l in STORE.read_text(encoding="utf-8").splitlines():
        j = json.loads(l); seen.add((j.get("episode_id"), j.get("url")))

def save(rows, key):
    rows = [r for r in rows if (r["episode_id"], r["url"]) not in seen]
    seen.update((r["episode_id"], r["url"]) for r in rows)
    with STORE.open("a", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with DONE.open("a", encoding="utf-8") as f: f.write(json.dumps({"key": key}) + "\n")

for r in q.itertuples():
  for c0, c1 in month_chunks(r.window_start.date(), r.window_end.date()):
    query_hash = hashlib.sha256(f"{r.query}|{c0}|{c1}".encode()).hexdigest()[:12]
    tag = f"{c0:%Y-%m}:{query_hash}"
    if "gnews" in a.sources and (r.episode_id, f"{r.language}@{tag}", "gnews2") not in done:
        res = retry_acquisition(discover_google_news_rss, r.query, c0, c1, language=r.language, limiter=lim, session=session)
        cap = " CAP-HIT" if len(res.records) >= 100 else ""
        print(r.episode_id, tag, r.language, "gnews", res.status.value, len(res.records) , (res.error_message or "") + cap)
        if res.status.value == "SUCCESS":
            save([{"article_id": hashlib.md5((x["url"] or "").encode()).hexdigest(), "episode_id": r.episode_id,
                   "title": x["title"], "url": x["url"], "publisher": x.get("publisher"), "language": r.language,
                   "published": (x["seendate"] or "")[:10], "source": "google_news_rss", "query_version": "v2", "verification_status": "UNVERIFIED"}
                  for x in res.records], (r.episode_id, f"{r.language}@{tag}", "gnews2"))
        else:
            failures += 1
    if MC is not None and (r.episode_id, f"{r.language}@{tag}", "mediacloud") not in done:
        # the collection is already Tunisia-only, so drop the country word and keep the OR-group parenthesised
        mcq = r.query.replace("Tunisie ", "", 1).replace("تونس ", "", 1)
        try:
            for wait in (0, 30, 60, 120):          # back off on HTTP 429 (rate limited)
                time.sleep(wait or 1.5)
                try:
                    stories, _ = MC.story_list(mcq, c0, c1, collection_ids=[34412348], page_size=100); break
                except Exception as e:
                    if "429" not in str(e) or wait == 120: raise
                    print(r.episode_id, tag, r.language, "mediacloud 429, waiting", wait * 2 or 30, "s")
            print(r.episode_id, tag, r.language, "mediacloud OK", len(stories), " CAP-HIT" if len(stories) >= 100 else "")
            save([{"article_id": str(s.get("id")), "episode_id": r.episode_id, "title": s.get("title"), "url": s.get("url"),
                   "publisher": s.get("media_name"), "language": s.get("language"),
                   "published": str(s.get("publish_date") or "")[:10], "source": "media_cloud",
                   "verification_status": "UNVERIFIED"} for s in stories], (r.episode_id, f"{r.language}@{tag}", "mediacloud"))
        except Exception as e:
            failures += 1
            print(r.episode_id, tag, "mediacloud FAILED", type(e).__name__)

if failures:
    sys.exit(f"{failures} news queries failed. Successful queries were saved for retry.")
