r"""python scripts\review_retrieval.py [--embedder qwen|hash] [--episodes ID1,ID2,ID3] [--top-k 5]
Step 3 gate: prints the top retrieved headlines for a few episodes so you can judge
whether they are about the right period and topic. Default: the 3 highest-severity
episodes that have news. Nothing here is verified evidence."""
import argparse, json, sys
from datetime import date
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import NEWS_DIR, SCRAPED_DIR
from src.event_analysis.episode_report import SERIES_QUERY, tag_text
from src.news_intelligence.collection.store import load_articles
from src.rag import Document, HashingEmbedder, HybridRetriever

ap = argparse.ArgumentParser(); ap.add_argument("--embedder", default="hash", choices=["hash", "qwen"])
ap.add_argument("--episodes", default=""); ap.add_argument("--top-k", type=int, default=5); a = ap.parse_args()
store = NEWS_DIR / "articles.jsonl"
rows = load_articles(store)
embed = HashingEmbedder()
if a.embedder == "qwen":
    from src.nlp.embeddings import encode_texts
    from src.rag.cache import CachedEmbedder
    embed = CachedEmbedder(lambda t: encode_texts(list(t)).vectors, SCRAPED_DIR / "embed_cache_qwen.npz")
docs = []
for j in rows:
    try: pub = date.fromisoformat(j["published"])
    except Exception: pub = None
    docs.append(Document(j["article_id"] + "|" + j["episode_id"], j["title"] or "", pub, j.get("source", ""), j.get("language", ""), j))
R = HybridRetriever(embed); R.add(docs)
eps = pd.read_csv(SCRAPED_DIR / "anomaly_episodes.csv", parse_dates=["window_start", "window_end"]).set_index("episode_id")
sev = pd.read_csv(SCRAPED_DIR / "attribution_episodes.csv").set_index("episode_id")
have = pd.Series([j["episode_id"] for j in rows]).value_counts()
ids = [x for x in a.episodes.split(",") if x] or list(
    sev.loc[sev.index.intersection(have.index)].assign(_t=lambda d: d.severity_tier.map({"confirmed": 0, "strong": 1, "moderate": 2, "weak": 3}))
    .sort_values(["_t", "max_abs_stl_z"], ascending=[True, False]).index[:3])
for eid in ids:
    ep = eps.loc[eid]
    print(f"\n=== {eid} | {sev.loc[eid].severity_tier} | window {ep.window_start:%Y-%m} to {ep.window_end:%Y-%m} | {have.get(eid, 0)} articles")
    mine = [d for d in R.docs if d.meta["episode_id"] == eid]
    tagged = sum(bool(tag_text(d.text)) for d in mine)
    print(f"    tagged by theme: {tagged}/{len(mine)}")
    Q = SERIES_QUERY[eps.loc[eid].series]
    for d, sc in [(d, s) for d, s in R.search(Q, k=len(R.docs) or 1, start=(ep.window_start).date(), end=(ep.window_end + pd.DateOffset(months=1)).date()) if d.meta["episode_id"] == eid][:a.top_k]:
        print(f"  {sc:5.2f} {d.published} [{d.language}/{d.source[:6]}] {d.text[:110]} | {','.join(tag_text(d.text)) or '-'}")
