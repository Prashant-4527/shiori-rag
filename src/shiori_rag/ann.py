"""Compare FAISS index types: exact (Flat), clustered (IVF) and graph (HNSW)."""

import time

import faiss
import numpy as np


def clustered_vectors(
    n: int, dim: int, seed: int = 0, clusters: int = 50, noise: float = 0.8
) -> np.ndarray:
    """Synthetic unit-length vectors that form clusters, a little like real embeddings."""
    rng = np.random.default_rng(seed)
    centers = rng.normal(size=(clusters, dim))
    points = centers[rng.integers(0, clusters, size=n)] + noise * rng.normal(size=(n, dim))
    points /= np.linalg.norm(points, axis=1, keepdims=True)
    return np.ascontiguousarray(points, dtype="float32")


def build_flat(vectors: np.ndarray) -> faiss.Index:
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index


def build_ivf(vectors: np.ndarray, nlist: int, nprobe: int) -> faiss.Index:
    # The factory string builds the index and its internal quantizer together.
    index = faiss.index_factory(vectors.shape[1], f"IVF{nlist},Flat", faiss.METRIC_INNER_PRODUCT)
    index.train(vectors)
    index.add(vectors)
    index.nprobe = nprobe
    return index


def build_hnsw(vectors: np.ndarray, m: int, ef_construction: int, ef_search: int) -> faiss.Index:
    index = faiss.IndexHNSWFlat(vectors.shape[1], m, faiss.METRIC_INNER_PRODUCT)
    index.hnsw.efConstruction = ef_construction
    index.add(vectors)
    index.hnsw.efSearch = ef_search
    return index


def search_all(index: faiss.Index, queries: np.ndarray, k: int) -> tuple[np.ndarray, float]:
    """Search one query at a time. Returns the ids and the mean milliseconds per query."""
    ids = np.empty((len(queries), k), dtype="int64")
    seconds = []
    for row, query in enumerate(queries):
        start = time.perf_counter()
        _, found = index.search(query.reshape(1, -1), k)
        seconds.append(time.perf_counter() - start)
        ids[row] = found[0]
    return ids, 1000 * float(np.mean(seconds))


def recall_at_k(found, truth):
    if found.shape != truth.shape or found.ndim != 2:
        raise ValueError("Expected matching 2D arrays")

    recalls = []

    for f, t in zip(found, truth, strict=True):
        f_set = set(f[f >= 0].tolist())
        t_set = set(t[t >= 0].tolist())

        if not t_set:
            raise ValueError("No valid ground-truth IDs")

        recalls.append(
            len(f_set & t_set) / len(t_set)
        )

    return float(np.mean(recalls))