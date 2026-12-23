"""Dense retrieval: embeddings plus a FAISS index."""

import faiss
import numpy as np

from shiori_rag.embeddings import Encode


class DenseIndex:
    """Exact nearest-neighbour search. On unit-length vectors, inner product is cosine similarity."""

    def __init__(self, vectors: np.ndarray):
        vectors = np.ascontiguousarray(vectors, dtype="float32")
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search(self, query: np.ndarray, k: int) -> tuple[list[float], list[int]]:
        query = np.ascontiguousarray(query.reshape(1, -1), dtype="float32")
        scores, ids = self.index.search(query, min(k, self.index.ntotal))
        return scores[0].tolist(), ids[0].tolist()


class DenseRetriever:
    """Callable (question, lang) -> chunks, best first."""

    def __init__(
        self,
        chunks: list[dict],
        encode: Encode,
        vectors: np.ndarray,
        top_k: int = 10,
        query_prefix: str = "",
    ):
        self.chunks, self.encode, self.top_k = chunks, encode, top_k
        self.query_prefix = query_prefix
        self.index = DenseIndex(vectors)

    def __call__(self, question: str, lang: str) -> list[dict]:
        query = self.encode([self.query_prefix + question])[0]
        _, ids = self.index.search(query, self.top_k)
        return [self.chunks[i] for i in ids if i != -1]