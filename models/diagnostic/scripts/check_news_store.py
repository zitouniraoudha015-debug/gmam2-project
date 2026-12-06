r"""python scripts\check_news_store.py
Step gate for the news scrape: validates data/raw/news/articles.jsonl against
data/processed/news_check_queue.csv and prints a per-episode coverage table.
Exit code 0 = pass, 1 = fail."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import NEWS_DIR, SCRAPED_DIR

store = NEWS_DIR / "articles.jsonl"
if not store.exists(): sys.exit("FAIL: no articles.jsonl yet (run scripts\\scrape_news.py)")
a = pd.DataFrame([json.loads(l) for l in store.read_text(encoding="utf-8").splitlines() if l.strip()])
q = pd.read_csv(SCRAPED_DIR / "news_check_queue.csv", parse_dates=["window_start", "window_end"])
win = q.groupby("episode_id").agg(ws=("window_start", "min"), we=("window_end", "max"))
problems = []
for c in ["article_id", "episode_id", "title", "url", "published", "source", "verification_status"]:
    if c not in a: problems.append(f"missing column {c}")
if not problems:
    if (a.verification_status != "UNVERIFIED").any(): problems.append("some articles are not UNVERIFIED")
    if a.title.fillna("").str.strip().eq("").any(): problems.append("empty titles")
    d = a.duplicated(["episode_id", "url"]).sum()
    if d: problems.append(f"{d} duplicate (episode, url) rows")
    a["pub"] = pd.to_datetime(a.published, errors="coerce")
    bad_date = a.pub.isna().sum()
    j = a.join(win, on="episode_id")
    out = ((j.pub < j.ws - pd.DateOffset(days=1)) | (j.pub > j.we + pd.DateOffset(months=1))).sum()
    print(f"articles: {len(a)} | episodes with news: {a.episode_id.nunique()} / {win.shape[0]} in queue")
    print(f"missing/invalid dates: {bad_date} | outside window: {out}")
    if len(a) and out / len(a) > 0.2: problems.append(f"{out} articles fall outside their window (>20%)")
    print(a.groupby(["episode_id", "source"]).size().unstack(fill_value=0).to_string())
print("PASS" if not problems else "FAIL: " + "; ".join(problems))
sys.exit(1 if problems else 0)