"""Retrieval by direction (question language -> document language) on the dev questions."""

import argparse

from shiori_rag.bm25 import Bm25Retriever
from shiori_rag.chunking import chunk_corpus, read_pages
from shiori_rag.crosslingual import direction_questions, doc_languages, subset
from shiori_rag.dense import DenseRetriever
from shiori_rag.embeddings import Encoder, embed_corpus
from shiori_rag.evalset import load_questions
from shiori_rag.metrics import evaluate, ranked_pages, summarize

MODELS = {
    "bge-m3": {"name": "BAAI/bge-m3", "query": "", "passage": ""},
    "e5-large": {"name": "intfloat/multilingual-e5-large", "query": "query: ", "passage": "passage: "},
}
DIRECTIONS = [("en", "en"), ("en", "ja"), ("ja", "ja"), ("ja", "en")]


def report(system, query_lang, doc_lang_, questions, retrieve):
    label = f"{system:<10}{query_lang}->{doc_lang_:<5}{len(questions):>3}"
    if not questions:
        print(label + "  no questions")
        return
    at1 = summarize(evaluate(questions, retrieve, k=1))["all"]
    at5 = summarize(evaluate(questions, retrieve, k=5))["all"]
    at10 = summarize(evaluate(questions, retrieve, k=10))["all"]
    low, high = at1["hit_ci"]
    print(f"{label}{at1['hit']:>8.2f}{f'({low:.2f}-{high:.2f})':>14}{at5['hit']:>7.2f}{at10['rr']:>6.2f}")


def show_misses(questions, retrieve):
    rows = {r["id"]: r for r in evaluate(questions, retrieve, k=5)}
    for q in questions:
        if rows[q["id"]]["hit"] == 0:
            print(f"    miss {q['id']}: {q['question']}")
            for doc, n in ranked_pages(retrieve(q["question"], q["lang"]))[:3]:
                print(f"         got {doc.replace('meti_trade_wp_', '')[:34]} p{n}")


def main(make_encoder=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", default=["bge-m3"], choices=list(MODELS))
    parser.add_argument("--failures", action="store_true")
    args = parser.parse_args()
    make_encoder = make_encoder or Encoder

    pages = read_pages()
    doc_lang = doc_languages(pages)
    chunks = chunk_corpus(pages, 400, 60)
    dev = [q for q in load_questions() if q["split"] == "dev"]  # the test split stays sealed

    print(f"{'system':<10}{'direction':<10}{'n':>0}{'hit@1':>8}{'(95% CI)':>14}{'hit@5':>7}{'MRR':>6}")
    for query_lang, language in DIRECTIONS:
        questions = direction_questions(dev, doc_lang, query_lang, language)
        side = [c for c in chunks if c["lang"] == language]
        report("BM25", query_lang, language, questions, Bm25Retriever(side, "C"))

    for key in args.models:
        model = MODELS[key]
        encoder = make_encoder(model["name"])
        texts = [model["passage"] + c["text_search"] for c in chunks]
        vectors = embed_corpus(encoder, model["name"], texts)
        for query_lang, language in DIRECTIONS:
            questions = direction_questions(dev, doc_lang, query_lang, language)
            side, side_vectors = subset(chunks, vectors, language)
            retrieve = DenseRetriever(side, encoder, side_vectors, query_prefix=model["query"])
            report(key, query_lang, language, questions, retrieve)
            if args.failures and questions:
                show_misses(questions, retrieve)


if __name__ == "__main__":
    main()