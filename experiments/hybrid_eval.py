"""BM25, dense and RRF hybrid on the dev questions: overall and by question type."""

import argparse

from shiori_rag.bm25 import Bm25Retriever
from shiori_rag.chunking import chunk_corpus, read_pages
from shiori_rag.dense import DenseRetriever
from shiori_rag.embeddings import MODEL_NAME, Encoder, embed_corpus
from shiori_rag.evalset import load_questions
from shiori_rag.hybrid import HybridRetriever
from shiori_rag.metrics import evaluate, summarize

DEPTH = 50  # how many candidates each retriever hands to the fusion
GRID = [("1:1 k=60", [1, 1], 60), ("1:1 k=10", [1, 1], 10), ("BM25 2:1", [2, 1], 60), ("dense 2:1", [1, 2], 60)]


def report(name, retrieve, dev):
    at1, at5, at10 = (summarize(evaluate(dev, retrieve, k=k))["all"] for k in (1, 5, 10))
    by_type = summarize(evaluate(dev, retrieve, k=5), "type")
    cross = by_type.get("cross-lingual", {"hit": float("nan")})["hit"]
    low, high = at1["hit_ci"]
    print(
        f"{name:<22}{at1['hit']:>6.2f}{f'({low:.2f}-{high:.2f})':>14}{at5['hit']:>7.2f}"
        f"{at10['rr']:>6.2f}{at10['ndcg']:>6.2f}{cross:>9.2f}"
    )


def main(encoder=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, default=400)
    parser.add_argument("--overlap", type=int, default=60)
    args = parser.parse_args()

    dev = [q for q in load_questions() if q["split"] == "dev"]  # the test split stays sealed
    chunks = chunk_corpus(read_pages(), args.size, args.overlap)
    encoder = encoder or Encoder()
    vectors = embed_corpus(encoder, MODEL_NAME, [c["text_search"] for c in chunks])
    bm25 = Bm25Retriever(chunks, "C", top_k=DEPTH)
    dense = DenseRetriever(chunks, encoder, vectors, top_k=DEPTH)

    print(f"{'system':<22}{'hit@1':>6}{'(95% CI)':>14}{'hit@5':>7}{'MRR':>6}{'nDCG':>6}{'cross@5':>9}")
    report("BM25", bm25, dev)
    report("Dense (bge-m3)", dense, dev)
    for name, weights, k in GRID:
        report(f"Hybrid {name}", HybridRetriever([bm25, dense], weights, k), dev)


if __name__ == "__main__":
    main()