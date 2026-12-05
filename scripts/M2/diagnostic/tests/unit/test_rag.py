from datetime import date

from src.rag import Document, HashingEmbedder, HybridRetriever


def _r():
    r = HybridRetriever(HashingEmbedder())
    r.add([
        Document("a", "Coupure de courant STEG Tunis canicule juillet", date(2020, 7, 10)),
        Document("b", "Strike at phosphate company Gafsa protests", date(2020, 7, 12)),
        Document("c", "Coupure de courant STEG hiver", date(2018, 1, 5)),
        Document("d", "Coupure de courant sans date", None),
    ])
    return r


def test_relevant_doc_first_and_dedup_ids():
    r = _r(); r.add([Document("a", "duplicate id ignored", date(2020, 7, 10))])
    assert len(r.docs) == 4
    assert r.search("coupure courant STEG", k=1)[0][0].doc_id in {"a", "c", "d"}


def test_date_window_filters_and_excludes_undated():
    ids = [d.doc_id for d, _ in _r().search("coupure courant STEG", k=5, start=date(2020, 6, 1), end=date(2020, 8, 1))]
    assert ids == ["a", "b"] or ids[0] == "a"
    assert "c" not in ids and "d" not in ids
