from unittest.mock import MagicMock

import requests

from scripts.probe_sources import find_links, probe

HTML = ('<a href="/fr/conjoncture-mai-2026.pdf">Conjoncture énergétique mai 2026</a>'
        '<a href="/contact">Contact</a><a href="/a.pdf">Taux de change</a>')


def test_find_links_matches_accented_text_and_resolves_urls():
    out = find_links(HTML, "http://x.tn/page", ["conjoncture", "taux de change"])
    assert out[0][1] == "http://x.tn/fr/conjoncture-mai-2026.pdf" and len(out) == 2


def test_probe_survives_network_errors():
    s = MagicMock(); s.get.side_effect = requests.ConnectionError("blocked")
    rows = probe(s)
    assert len(rows) == 6 and all(str(r["status"]).startswith("ERROR") for r in rows)
