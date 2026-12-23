"""Dense retrieval (bge-m3 + FAISS) next to BM25, scored on the dev questions only."""

import argparse

from shiori_rag.bm25 import Bm25Retriever
from shiori_rag.chunking import chunk_corpus, read_pages
from shiori_rag.dense import DenseRetriever
from shiori_rag.embeddings import MODEL_NAME, Encoder, embed_corpus
from shiori_rag.evalset import load_questions
from shiori_rag.metrics import evaluate, ranked_pages, summarize


def short(page):
    return f"{page[0].replace('meti_trade_wp_', '')[:34]} p{page[1]}"


def report(name, retrieve, dev):
    at5, at10 = evaluate(dev, retrieve, k=5), evaluate(dev, retrieve, k=10)
    total, by_lang, by_type = summarize(at5)["all"], summarize(at5, "lang"), summarize(at5, "type")
    low, high = total["hit_ci"]
    cross = by_type.get("cross-lingual", {"hit": float("nan")})["hit"]
    ten = summarize(at10)["all"]
    print(
        f"{name:<18}{total['hit']:>7.2f}{f'({low:.2f}-{high:.2f})':>14}{ten['hit']:>8.2f}"
        f"{ten['rr']:>6.2f}{ten['ndcg']:>6.2f}{by_lang['en']['hit']:>6.2f}"
        f"{by_lang['ja']['hit']:>6.2f}{cross:>9.2f}"
    )


def failures(retrieve, dev):
    rows = {r["id"]: r for r in evaluate(dev, retrieve, k=5)}
    for q in dev:
        if q["answerable"] and rows[q["id"]]["hit"] == 0:
            gold = {(p["doc_id"], p["pdf_page"]) for g in q["evidence"] for p in g["pages"]}
            print(f"\n{q['id']} [{q['lang']}, {q['type']}] {q['question']}")
            print("  gold:", "; ".join(short(p) for p in sorted(gold)[:4]))
            for page in ranked_pages(retrieve(q["question"], q["lang"]))[:3]:
                print("  got :", short(page))


def main(encoder=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, default=400)
    parser.add_argument("--overlap", type=int, default=60)
    parser.add_argument("--failures", action="store_true")
    args = parser.parse_args()

    dev = [q for q in load_questions() if q["split"] == "dev"]  # the test split stays sealed
    chunks = chunk_corpus(read_pages(), args.size, args.overlap)
    encoder = encoder or Encoder()
    vectors = embed_corpus(encoder, MODEL_NAME, [c["text_search"] for c in chunks])
    print(f"{len(chunks)} chunks embedded, vector shape {vectors.shape}\n")

    dense = DenseRetriever(chunks, encoder, vectors)
    if args.failures:
        failures(dense, dev)
        return
    print(f"{'system':<18}{'hit@5':>7}{'(95% CI)':>14}{'hit@10':>8}{'MRR':>6}{'nDCG':>6}"
          f"{'en@5':>6}{'ja@5':>6}{'cross@5':>9}")
    report("BM25 (Sudachi C)", Bm25Retriever(chunks, "C"), dev)
    report("Dense (bge-m3)", dense, dev)


if __name__ == "__main__":
    main()