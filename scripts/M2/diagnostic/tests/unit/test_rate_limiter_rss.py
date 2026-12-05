"""Rate limiter + Google News RSS (no network)."""
from datetime import date
from unittest.mock import MagicMock

from src.fetch.rate_limiter import DomainRateLimiter
from src.news_intelligence.discovery.google_news_rss import build_query, discover_google_news_rss

RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>Coupure de courant a Tunis</title><link>https://news.google.com/a</link>
<pubDate>Tue, 12 May 2020 08:00:00 GMT</pubDate><source url="https://example.tn">Ex TN</source></item>
</channel></rss>"""


class Clock:
    def __init__(self): self.t = 100.0
    def __call__(self): return self.t
    def sleep(self, s): self.t += s


def test_limiter_enforces_gap_and_is_per_domain():
    c = Clock()
    lim = DomainRateLimiter(clock=c, sleep=c.sleep)
    assert lim.acquire("api.gdeltproject.org") == 0.0
    assert abs(lim.acquire("api.gdeltproject.org") - 6.0) < 1e-9
    assert lim.acquire("other.example") == 0.0
    c.t += 100
    assert lim.acquire("api.gdeltproject.org") == 0.0


def test_rss_parses_and_uses_limiter():
    c = Clock(); lim = DomainRateLimiter(clock=c, sleep=c.sleep)
    sess = MagicMock(); sess.get.return_value = MagicMock(status_code=200, content=RSS, text="")
    r = discover_google_news_rss("STEG", date(2020, 5, 1), date(2020, 6, 1), session=sess, limiter=lim)
    assert r.status.value == "SUCCESS" and len(r.records) == 1
    assert r.records[0]["seendate"].startswith("2020-05-12")
    assert "after:2020-05-01" in build_query("STEG", date(2020, 5, 1), date(2020, 6, 1))


def test_rss_http_error_is_failed_not_fabricated():
    sess = MagicMock(); sess.get.return_value = MagicMock(status_code=503, text="x", content=b"")
    r = discover_google_news_rss("STEG", date(2020, 5, 1), date(2020, 6, 1), session=sess)
    assert r.status.value == "FAILED" and r.records == []
