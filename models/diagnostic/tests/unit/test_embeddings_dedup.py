"""
Unit tests for src/nlp/embeddings.py (cosine similarity helper, device
resolution) and src/news_intelligence/deduplication/embedding_dedup.py
(union-find clustering). Uses precomputed vectors throughout to avoid
downloading real model weights in CI/test runs.
"""
import sys
from pathlib import Path

import numpy as np

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.nlp.embeddings import cosine_similarity_matrix, _resolve_device  # noqa: E402
from TEI.src.news_intelligence.deduplication.embedding_dedup import (  # noqa: E402
    find_near_duplicates,
)


def test_cosine_similarity_matrix_identical_vectors():
    vecs = np.array([[1.0, 0.0], [1.0, 0.0]])
    sim = cosine_similarity_matrix(vecs)
    assert sim.shape == (2, 2)
    assert abs(sim[0, 1] - 1.0) < 1e-6


def test_cosine_similarity_matrix_orthogonal_vectors():
    vecs = np.array([[1.0, 0.0], [0.0, 1.0]])
    sim = cosine_similarity_matrix(vecs)
    assert abs(sim[0, 1]) < 1e-6


def test_resolve_device_cpu_forced():
    assert _resolve_device("cpu") == "cpu"


def test_find_near_duplicates_clusters_similar_vectors():
    vecs = np.array([[1.0, 0.0, 0.0], [0.99, 0.01, 0.0], [0.0, 1.0, 0.0]])
    records = [{"text": "a"}, {"text": "b"}, {"text": "c"}]
    clusters = find_near_duplicates(records, precomputed_vectors=vecs, threshold=0.9)

    # record 0 and 1 should be merged, record 2 stands alone
    cluster_sizes = sorted(len(c) for c in clusters)
    assert cluster_sizes == [1, 2]


def test_find_near_duplicates_empty_and_singleton():
    assert find_near_duplicates([]) == []
    single = find_near_duplicates([{"text": "only"}], precomputed_vectors=np.array([[1.0]]))
    assert single == [[0]]


def test_find_near_duplicates_preserves_all_indices():
    vecs = np.array([[1.0, 0.0], [0.0, 1.0], [0.0, 1.0]])
    records = [{"text": "a"}, {"text": "b"}, {"text": "c"}]
    clusters = find_near_duplicates(records, precomputed_vectors=vecs, threshold=0.9)
    all_indices = sorted(i for cluster in clusters for i in cluster)
    assert all_indices == [0, 1, 2]
