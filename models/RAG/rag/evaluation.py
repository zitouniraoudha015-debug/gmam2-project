from typing import Iterable


def precision_at_k(relevant: set[str], ranked_ids: Iterable[str], k: int) -> float:
    ranked = list(ranked_ids)[:k]
    if not ranked:
        return 0.0
    return sum(item in relevant for item in ranked) / len(ranked)


def recall_at_k(relevant: set[str], ranked_ids: Iterable[str], k: int) -> float:
    ranked = list(ranked_ids)[:k]
    if not relevant:
        return 0.0
    return len(relevant.intersection(ranked)) / len(relevant)


def reciprocal_rank(relevant: set[str], ranked_ids: Iterable[str]) -> float:
    for rank, item in enumerate(ranked_ids, start=1):
        if item in relevant:
            return 1.0 / rank
    return 0.0


def mean_reciprocal_rank(relevance_sets: Iterable[set[str]],
                         ranked_id_lists: Iterable[Iterable[str]]) -> float:
    scores = [
        reciprocal_rank(relevant, ranked)
        for relevant, ranked in zip(relevance_sets, ranked_id_lists)
    ]
    return sum(scores) / len(scores) if scores else 0.0


def year_accuracy(ranked_chunks, requested_year: int) -> float:
    if not ranked_chunks:
        return 0.0
    matching = sum(
        requested_year in chunk.reporting_years
        for chunk in ranked_chunks
    )
    return matching / len(ranked_chunks)
