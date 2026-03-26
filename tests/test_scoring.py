"""compute_scores and update penalty."""

import pytest

from rag_recommender.schema import DataProfile, QueryPattern, UpdateCadence
from rag_recommender.scoring import _update_penalty_vector, compute_scores
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights


def test_update_penalty_increases_with_cadence() -> None:
    base = dict(
        unstructured_text_fraction=0.5,
        structured_or_tabular_fraction=0.5,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
        dominant_query_pattern=QueryPattern.KEYWORD,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    p_static = DataProfile(**base, update_cadence=UpdateCadence.STATIC)
    p_rt = DataProfile(**base, update_cadence=UpdateCadence.NEAR_REALTIME)
    assert _update_penalty_vector(p_rt) > _update_penalty_vector(p_static)


def test_custom_weights_change_scores(minimal_profile: DataProfile) -> None:
    d = DEFAULT_SCORING_WEIGHTS.to_dict()
    d["trad_unstructured"] = 5.0
    d["vect_structured"] = 0.01
    d["hyb_corpus_mix"] = 0.01
    w = ScoringWeights.from_dict(d)
    s_default = compute_scores(minimal_profile)
    s_tuned = compute_scores(minimal_profile, w)
    assert s_tuned.traditional > s_default.traditional


def test_scores_respect_floor_and_ceiling(minimal_profile: DataProfile) -> None:
    w = ScoringWeights.from_dict(
        {
            **DEFAULT_SCORING_WEIGHTS.to_dict(),
            "trad_unstructured": 100.0,
            "score_floor": 0.2,
            "score_ceiling": 1.0,
        }
    )
    s = compute_scores(minimal_profile, w)
    assert s.traditional == pytest.approx(1.0)
    assert s.vectorless >= 0.2
    assert s.hybrid >= 0.2


def test_docs_fixture_favors_traditional(profile_docs_kb: DataProfile) -> None:
    s = compute_scores(profile_docs_kb)
    assert s.traditional >= s.vectorless
    assert s.traditional >= s.hybrid


def test_erp_fixture_favors_vectorless(profile_erp_sql: DataProfile) -> None:
    s = compute_scores(profile_erp_sql)
    assert s.vectorless >= s.traditional
    assert s.vectorless >= s.hybrid
