"""Read the scraped-article store. Google News articles scraped before the country
term was added to the query (no `query_version`) contain foreign results and are skipped."""
from __future__ import annotations

import json
from pathlib import Path


def load_articles(path="data/raw/news/articles.jsonl", drop_legacy_google: bool = True) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    if drop_legacy_google:
        rows = [r for r in rows if r.get("source") != "google_news_rss" or r.get("query_version")]
    return rows
