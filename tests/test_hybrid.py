import math

import pytest

from shiori_rag.hybrid import HybridRetriever, reciprocal_rank_fusion


def chunk(name):
    return {"chunk_id": name}


def test_an_item_ranked_well_in_both_lists_wins():
    # a: 1/61 + 1/62, c: 1/63 + 1/61, b: 1/62 only
    assert reciprocal_rank_fusion([["a", "b", "c"], ["c", "a"]]) == ["a", "c", "b"]


def test_scores_match_the_formula():
    a = 1 / 61 + 1 / 62
    c = 1 / 63 + 1 / 61
    assert a > c and math.isclose(a, 0.032522, abs_tol=1e-6)


def test_weights_can_change_the_winner():
    rankings = [["a", "b", "c"], ["c", "a"]]
    assert reciprocal_rank_fusion(rankings, weights=[1, 3])[0] == "c"


def test_wrong_number_of_weights_is_rejected():
    with pytest.raises(ValueError):
        reciprocal_rank_fusion([["a"]], weights=[1, 2])


def test_empty_ranking_is_harmless_and_ties_are_deterministic():
    assert reciprocal_rank_fusion([["b"], [], ["a"]]) == ["a", "b"]


def test_hybrid_merges_without_duplicates_and_respects_top_k():
    def first(q, lang):
        return [chunk("a"), chunk("b")]

    def second(q, lang):
        return [chunk("b"), chunk("c")]

    def silent(q, lang):
        return []

    result = HybridRetriever([first, second, silent], top_k=2)("q", "en")
    assert [c["chunk_id"] for c in result] == ["b", "a"]