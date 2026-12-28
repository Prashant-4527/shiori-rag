import zlib

import numpy as np

from shiori_rag.dense import DenseIndex, DenseRetriever
from shiori_rag.embeddings import cache_path, embed_corpus


def fake_encode(texts: list[str]) -> np.ndarray:
    """Stand-in model: hash character triples into 128 buckets."""
    out = np.zeros((len(texts), 128), dtype="float32")
    for row, text in enumerate(texts):
        text = text.lower()
        for i in range(len(text) - 2):
            out[row, zlib.crc32(text[i : i + 3].encode()) % 128] += 1
    norms = np.linalg.norm(out, axis=1, keepdims=True)
    return out / np.maximum(norms, 1e-9)


TEXTS = [
    "tariff shock raised uncertainty for exporters",
    "supply chain resilience and critical minerals",
    "digital services trade is growing quickly",
]


def test_cache_encodes_once_and_reloads_from_disk(tmp_path):
    calls = []

    def counting(texts):
        calls.append(len(texts))
        return fake_encode(texts)

    first = embed_corpus(counting, "m", TEXTS, tmp_path)
    second = embed_corpus(counting, "m", TEXTS, tmp_path)
    assert calls == [3] and np.array_equal(first, second)


def test_cache_name_changes_with_model_or_text(tmp_path):
    base = cache_path("m", TEXTS, tmp_path)
    assert base != cache_path("other-model", TEXTS, tmp_path)
    assert base != cache_path("m", [*TEXTS[:-1], "changed"], tmp_path)
    assert base == cache_path("m", list(TEXTS), tmp_path)


def test_index_returns_the_nearest_vector_first():
    vectors = fake_encode(TEXTS)
    scores, ids = DenseIndex(vectors).search(vectors[2], k=3)
    assert ids[0] == 2 and abs(scores[0] - 1.0) < 1e-5
    assert scores == sorted(scores, reverse=True)


def test_score_is_the_dot_product_of_unit_vectors():
    vectors = fake_encode(TEXTS)
    scores, ids = DenseIndex(vectors).search(vectors[0], k=3)
    for score, i in zip(scores, ids):
        assert abs(score - float(vectors[0] @ vectors[i])) < 1e-5


def test_k_larger_than_the_corpus_gives_no_placeholder_ids():
    vectors = fake_encode(TEXTS)
    _, ids = DenseIndex(vectors).search(vectors[0], k=50)
    assert len(ids) == 3 and -1 not in ids


def test_retriever_finds_the_matching_chunk_and_respects_top_k():
    chunks = [{"text_search": t, "doc_id": "d", "pdf_page": n} for n, t in enumerate(TEXTS, 1)]
    retrieve = DenseRetriever(chunks, fake_encode, fake_encode(TEXTS), top_k=2)
    result = retrieve("uncertainty after the tariff shock", "en")
    assert result[0]["pdf_page"] == 1 and len(result) == 2