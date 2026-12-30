"""Combine several retrievers with Reciprocal Rank Fusion (RRF)."""

from collections import defaultdict


def reciprocal_rank_fusion(
    rankings: list[list[str]], k: int = 60, weights: list[float] | None = None
) -> list[str]:
    """Each list adds weight / (k + rank) to every item it contains. Best total first."""
    if weights is None:
        weights = [1.0] * len(rankings)
    if len(weights) != len(rankings):
        raise ValueError("need exactly one weight per ranking")
    scores = defaultdict(float)
    for ranking, weight in zip(rankings, weights):
        for rank, item in enumerate(ranking, start=1):
            scores[item] += weight / (k + rank)
    return sorted(scores, key=lambda item: (-scores[item], item))


class HybridRetriever:
    """Callable (question, lang) -> chunks, fused from several retrievers."""

    def __init__(self, retrievers: list, weights: list[float] | None = None, k: int = 60, top_k: int = 10):
        self.retrievers, self.weights = retrievers, weights
        self.k, self.top_k = k, top_k

    def __call__(self, question: str, lang: str) -> list[dict]:
        results = [retrieve(question, lang) for retrieve in self.retrievers]
        by_id = {chunk["chunk_id"]: chunk for chunks in results for chunk in chunks}
        rankings = [[chunk["chunk_id"] for chunk in chunks] for chunks in results]
        fused = reciprocal_rank_fusion(rankings, self.k, self.weights)
        return [by_id[chunk_id] for chunk_id in fused[: self.top_k]]