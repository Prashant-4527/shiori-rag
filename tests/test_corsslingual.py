import numpy as np

from shiori_rag.crosslingual import (
    direction_questions,
    doc_languages,
    restrict_question,
    subset,
)

PAGES = [{"doc_id": "en", "lang": "en"}, {"doc_id": "ja", "lang": "ja"}]
DOC_LANG = doc_languages(PAGES)


def page(doc, n):
    return {"doc_id": doc, "pdf_page": n}


def question(*groups, lang="en", answerable=True, qid="q"):
    return {"id": qid, "lang": lang, "answerable": answerable, "evidence": [{"pages": list(g)} for g in groups]}


def test_restrict_keeps_only_pages_in_the_chosen_language():
    q = question([page("en", 1), page("ja", 2)])
    assert restrict_question(q, DOC_LANG, "ja")["evidence"] == [{"pages": [page("ja", 2)]}]
    assert q["evidence"][0]["pages"] == [page("en", 1), page("ja", 2)]  # original is not changed


def test_restrict_drops_a_question_when_any_group_has_no_page_left():
    q = question([page("en", 1), page("ja", 2)], [page("en", 3)])
    assert restrict_question(q, DOC_LANG, "ja") is None
    assert restrict_question(q, DOC_LANG, "en") is not None


def test_direction_filters_by_query_language_and_answerable():
    qs = [
        question([page("ja", 1)], lang="en", qid="a"),
        question([page("ja", 1)], lang="ja", qid="b"),
        question(lang="en", answerable=False, qid="c"),
        question([page("en", 1)], lang="en", qid="d"),
    ]
    assert [q["id"] for q in direction_questions(qs, DOC_LANG, "en", "ja")] == ["a"]


def test_subset_keeps_chunks_and_vectors_aligned():
    chunks = [{"lang": "en", "n": 0}, {"lang": "ja", "n": 1}, {"lang": "en", "n": 2}]
    vectors = np.array([[0.0], [1.0], [2.0]])
    kept, kept_vectors = subset(chunks, vectors, "en")
    assert [c["n"] for c in kept] == [0, 2]
    assert kept_vectors[:, 0].tolist() == [0.0, 2.0]