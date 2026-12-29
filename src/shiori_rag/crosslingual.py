"""Measure retrieval inside one language at a time: query language x document language."""

import numpy as np


def doc_languages(pages: list[dict]) -> dict[str, str]:
    return {p["doc_id"]: p["lang"] for p in pages}


def restrict_question(question: dict, doc_lang: dict[str, str], language: str) -> dict | None:
    """Keep only evidence pages written in `language`. None if any group has none left."""
    groups = []
    for group in question["evidence"]:
        kept = [p for p in group["pages"] if doc_lang[p["doc_id"]] == language]
        if not kept:
            return None
        groups.append({"pages": kept})
    return {**question, "evidence": groups}


def direction_questions(
    questions: list[dict], doc_lang: dict[str, str], query_lang: str, doc_language: str
) -> list[dict]:
    """Answerable questions asked in `query_lang` that have evidence in `doc_language`."""
    chosen = []
    for q in questions:
        if q["answerable"] and q["lang"] == query_lang:
            restricted = restrict_question(q, doc_lang, doc_language)
            if restricted:
                chosen.append(restricted)
    return chosen


def subset(chunks: list[dict], vectors: np.ndarray, language: str) -> tuple[list[dict], np.ndarray]:
    """Chunks of one language with their vectors, still in the same order."""
    keep = [i for i, c in enumerate(chunks) if c["lang"] == language]
    return [chunks[i] for i in keep], vectors[keep]