import json

from src.news_intelligence.collection.store import load_articles


def test_legacy_google_rows_skipped_but_kept_on_disk(tmp_path):
    p = tmp_path / "a.jsonl"
    rows = [{"source": "google_news_rss", "url": "1"},
            {"source": "google_news_rss", "url": "2", "query_version": "v2"},
            {"source": "media_cloud", "url": "3"}]
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    assert [r["url"] for r in load_articles(p)] == ["2", "3"]
    assert len(load_articles(p, drop_legacy_google=False)) == 3
    assert len(p.read_text().splitlines()) == 3
