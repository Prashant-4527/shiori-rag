"""FAISS index benchmark: exact Flat vs IVF vs HNSW, on real chunk vectors and on bigger synthetic corpora."""

import argparse
import time

import numpy as np

from shiori_rag.ann import (
    build_flat,
    build_hnsw,
    build_ivf,
    clustered_vectors,
    recall_at_k,
    search_all,
)
from shiori_rag.chunking import chunk_corpus, read_pages
from shiori_rag.embeddings import MODEL_NAME, Encoder, embed_corpus
from shiori_rag.evalset import load_questions

K = 10


def timed(builder, *args):
    start = time.perf_counter()
    index = builder(*args)
    return index, time.perf_counter() - start


def table(title, base, queries, configs):
    print(f"\n{title}  ({len(base)} vectors, {base.shape[1]} dims, {len(queries)} queries)")
    print(f"{'index':<28}{'build s':>10.5}{'ms/query':>10}{'recall@10':>11}")
    flat, build = timed(build_flat, base)
    truth, ms = search_all(flat, queries, K)
    print(f"{'Flat (exact)':<28}{build:>9.2f}{ms:>10.3f}{1.0:>11.3f}")
    for name, builder, args in configs:
        index, build = timed(builder, base, *args)
        found, ms = search_all(index, queries, K)
        print(f"{name:<28}{build:>9.2f}{ms:>10.3f}{recall_at_k(found, truth):>11.3f}")


def main(encoder=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=50_000, help="largest synthetic corpus")
    parser.add_argument("--no-real", action="store_true", help="skip the real chunk vectors")
    args = parser.parse_args()

    if not args.no_real:
        encoder = encoder or Encoder()
        chunks = chunk_corpus(read_pages(), 400, 60)
        base = embed_corpus(encoder, MODEL_NAME, [c["text_search"] for c in chunks])
        dev = [q["question"] for q in load_questions() if q["split"] == "dev"]
        queries = np.tile(encoder(dev), (20, 1))  # repeat the questions to get stable timings
        configs = [(f"IVF nlist=16 nprobe={p}", build_ivf, (16, p)) for p in (1, 4, 16)]
        configs += [(f"HNSW M=16 efSearch={e}", build_hnsw, (16, 100, e)) for e in (8, 32, 128)]
        table("Real chunk vectors", base, queries, configs)

    for n in (1_000, 10_000, 50_000):
        if n > args.max_n:
            continue
        data = clustered_vectors(n + 100, 1024, seed=n)
        nlist = max(4, min(int(4 * n**0.5), n // 39))
        configs = [
            (f"IVF nlist={nlist} nprobe=8", build_ivf, (nlist, 8)),
            ("HNSW M=32 efSearch=64", build_hnsw, (32, 100, 64)),
        ]
        table("Synthetic clustered vectors", data[:n], data[n:], configs)


if __name__ == "__main__":
    main()