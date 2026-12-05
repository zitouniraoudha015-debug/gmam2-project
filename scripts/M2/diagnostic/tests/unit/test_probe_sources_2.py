from scripts.probe_sources_2 import keyword_pages, mendeley_files, redirect_target


def test_redirect_detection_meta_and_js():
    assert redirect_target('<meta http-equiv="refresh" content="0; url=/fr/index.html">') == "/fr/index.html"
    assert redirect_target('<script>window.location = "http://x.tn/new"</script>') == "http://x.tn/new"
    assert redirect_target("<html>plain</html>") is None


def test_keyword_pages_accent_insensitive():
    pages = ["intro", "Cours moyen du Dinar contre USD", "Recettes touristiques cumulées"]
    assert keyword_pages(pages, ["dinar", "touristiques"]) == [(2, "Cours moyen du Dinar contre USD"), (3, "Recettes touristiques cumulées")]


def test_mendeley_file_listing_shapes():
    assert mendeley_files({"files": [{"filename": "a.csv", "size": 10, "download_url": "u"}]}) == ["a.csv (10 bytes) u"]
    assert mendeley_files({}) == []


def test_all_links_filters_by_extension_and_resolves():
    from scripts.probe_sources_2 import all_links
    html = '<a href="/r/a.pdf">Rapport</a><a href="/r/b.html">Page</a><a href="javascript:x()">js</a><a href="c.XLSX?x=1">Data</a>'
    assert [u for _, u in all_links(html, "http://s.tn/p/", (".pdf", ".xlsx"))] == ["http://s.tn/r/a.pdf", "http://s.tn/p/c.XLSX?x=1"]
    assert len(all_links(html, "http://s.tn/p/")) == 3
