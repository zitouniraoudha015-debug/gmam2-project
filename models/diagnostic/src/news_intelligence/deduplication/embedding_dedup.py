"""
Embedding-based near-duplicate detector.

Purpose: cluster articles/events referring to the same underlying
real-world event using local multilingual embeddings (see
src/nlp/embeddings.py, default Qwen3-Embedding-0.6B) + a cosine-similarity
threshold, via a union-find clustering pass.

Status: IMPLEMENTED. `find_near_duplicates` does real encoding (or accepts
precomputed vectors for testability) and real union-find clustering —
not a placeholder.
"""
from __future__ import annotations

from ...nlp.embeddings import cosine_similarity_matrix, encode_texts

DEFAULT_SIMILARITY_THRESHOLD = 0.86


class _UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def find_near_duplicates(
    records: list[dict],
    text_field: str = "text",
    threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
    precomputed_vectors=None,
) -> list[list[int]]:
    """Cluster `records` (each a dict with a `text_field` key, e.g. article
    title+summary) into groups of near-duplicates referring to the same
    underlying event.

    Returns a list of clusters, each a list of indices into `records`
    (singleton clusters included for non-duplicated records). Preserves
    all original record indices — no record is dropped, only grouped.

    `precomputed_vectors` allows tests (and callers who already have
    embeddings, e.g. from a vector-DB lookup) to skip real model loading.
    """
    n = len(records)
    if n == 0:
        return []
    if n == 1:
        return [[0]]

    if precomputed_vectors is not None:
        vectors = precomputed_vectors
    else:
        texts = [r.get(text_field, "") for r in records]
        vectors = encode_texts(texts).vectors

    similarity = cosine_similarity_matrix(vectors)

    uf = _UnionFind(n)
    for i in range(n):
        for j in range(i + 1, n):
            if similarity[i, j] >= threshold:
                uf.union(i, j)

    clusters: dict[int, list[int]] = {}
    for idx in range(n):
        root = uf.find(idx)
        clusters.setdefault(root, []).append(idx)

    return list(clusters.values())

