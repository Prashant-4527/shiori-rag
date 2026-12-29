import numpy as np

from shiori_rag.ann import (
    build_flat,
    build_hnsw,
    build_ivf,
    clustered_vectors,
    recall_at_k,
    search_all,
)

DIM, N, K = 32, 2000, 10


def make_data():
    data = clustered_vectors(N + 50, DIM, seed=3)
    base, queries = data[:N], data[N:]
    truth, _ = search_all(build_flat(base), queries, K)
    return base, queries, truth


def test_recall_counts_the_overlap_with_the_exact_answer():
    found, truth = np.array([[1, 2, 3]]), np.array([[1, 2, 9]])
    assert recall_at_k(found, truth) == 2 / 3


def test_flat_search_is_its_own_ground_truth():
    base, queries, truth = make_data()
    found, _ = search_all(build_flat(base), queries, K)
    assert recall_at_k(found, truth) == 1.0


def test_ivf_probing_every_cluster_is_exact_and_fewer_probes_never_help():
    base, queries, truth = make_data()
    few, _ = search_all(build_ivf(base, nlist=8, nprobe=1), queries, K)
    every, _ = search_all(build_ivf(base, nlist=8, nprobe=8), queries, K)
    assert recall_at_k(every, truth) == 1.0
    assert recall_at_k(few, truth) <= recall_at_k(every, truth)


def test_hnsw_with_a_wide_search_gets_high_recall():
    base, queries, truth = make_data()
    found, _ = search_all(build_hnsw(base, m=16, ef_construction=100, ef_search=128), queries, K)
    assert recall_at_k(found, truth) >= 0.95


def test_clustered_vectors_are_unit_length_and_repeatable():
    a, b = clustered_vectors(100, DIM, seed=1), clustered_vectors(100, DIM, seed=1)
    assert np.array_equal(a, b)
    assert np.allclose(np.linalg.norm(a, axis=1), 1.0, atol=1e-5)
    assert a.dtype == np.float32