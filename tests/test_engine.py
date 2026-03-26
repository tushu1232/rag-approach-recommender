"""recommend(), outcomes, tie-break, citations."""

from __future__ import annotations

import pytest

from rag_recommender.engine import OUTCOMES, recommend
from rag_recommender.schema import DataProfile, QueryPattern, UpdateCadence
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights


def test_example_profiles_match_expected(
    profile_docs_kb: DataProfile,
    profile_erp_sql: DataProfile,
    profile_mixed_hybrid: DataProfile,
) -> None:
    assert recommend(profile_docs_kb).recommended_approach == "traditional"
    assert recommend(profile_erp_sql).recommended_approach == "vectorless"
    assert recommend(profile_mixed_hybrid).recommended_approach == "hybrid"


def test_outcome_o1_for_traditional_low_pressure(profile_docs_kb: DataProfile) -> None:
    r = recommend(profile_docs_kb)
    assert r.outcome.id == "O1_dense_unstructured"
    assert {c.key for c in r.citations} == {"lewis2020_rag", "khattab2020_colbert"}


def test_outcome_o2_for_vectorless(profile_erp_sql: DataProfile) -> None:
    r = recommend(profile_erp_sql)
    assert r.outcome.id == "O2_structured_deterministic"
    assert {c.key for c in r.citations} == {"robertson2009_bm25", "liu2025_text2sql_survey"}


def test_outcome_o3_for_hybrid_mixed(profile_mixed_hybrid: DataProfile) -> None:
    r = recommend(profile_mixed_hybrid)
    assert r.outcome.id == "O3_hybrid_router"
    assert {c.key for c in r.citations} == {"gao2024_survey", "singh2026_vectorless_practitioner"}


def test_outcome_o4_traditional_high_cost() -> None:
    p = DataProfile(
        name="costly_wiki",
        unstructured_text_fraction=0.95,
        structured_or_tabular_fraction=0.05,
        requires_exact_identifiers=0.1,
        semantic_query_ambiguity=0.7,
        cost_or_latency_pressure=0.65,
        update_cadence=UpdateCadence.PERIODIC,
        dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    r = recommend(p)
    assert r.recommended_approach == "traditional"
    assert r.outcome.id == "O4_cost_sensitive_semantic"


def test_outcome_o4_traditional_frequent_updates() -> None:
    p = DataProfile(
        name="churn_wiki",
        unstructured_text_fraction=0.95,
        structured_or_tabular_fraction=0.05,
        requires_exact_identifiers=0.1,
        semantic_query_ambiguity=0.75,
        cost_or_latency_pressure=0.2,
        update_cadence=UpdateCadence.NEAR_REALTIME,
        dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    r = recommend(p)
    assert r.recommended_approach == "traditional"
    assert r.outcome.id == "O4_cost_sensitive_semantic"


def test_outcome_o4_hybrid_branch_low_mix_high_cost() -> None:
    p = DataProfile(
        name="edge_hybrid_o4",
        unstructured_text_fraction=0.9,
        structured_or_tabular_fraction=0.1,
        requires_exact_identifiers=0.2,
        semantic_query_ambiguity=0.3,
        cost_or_latency_pressure=0.5,
        update_cadence=UpdateCadence.STATIC,
        dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    w = ScoringWeights.from_dict(
        {
            **DEFAULT_SCORING_WEIGHTS.to_dict(),
            "traditional_output_scale": 0.2,
            "vectorless_output_scale": 0.2,
            "hybrid_output_scale": 3.0,
            "close_margin": 0.01,
        }
    )
    r = recommend(p, w)
    assert r.recommended_approach == "hybrid"
    assert r.outcome.id == "O4_cost_sensitive_semantic"


def test_tie_break_forces_hybrid(monkeypatch: pytest.MonkeyPatch) -> None:
    import rag_recommender.scoring as scoring_mod

    def fake_scores(profile, weights=None):
        return scoring_mod.ApproachScores(traditional=2.0, vectorless=2.0, hybrid=0.5)

    monkeypatch.setattr(scoring_mod, "compute_scores", fake_scores)
    p = DataProfile(
        name="tie",
        unstructured_text_fraction=0.5,
        structured_or_tabular_fraction=0.5,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
        update_cadence=UpdateCadence.STATIC,
        dominant_query_pattern=QueryPattern.KEYWORD,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    r = recommend(p)
    assert r.recommended_approach == "hybrid"


def test_rationale_includes_hybrid_hint_when_hybrid(profile_mixed_hybrid: DataProfile) -> None:
    r = recommend(profile_mixed_hybrid)
    assert any("Hybrid:" in b for b in r.rationale_bullets)


def test_all_outcomes_registered() -> None:
    assert set(OUTCOMES.keys()) == {
        "O1_dense_unstructured",
        "O2_structured_deterministic",
        "O3_hybrid_router",
        "O4_cost_sensitive_semantic",
    }
    for o in OUTCOMES.values():
        assert o.primary_approach in ("traditional", "vectorless", "hybrid")
        assert o.citation_keys


def test_outcome_o3_hybrid_when_cheap_and_not_mixed_queries() -> None:
    """Hybrid wins but corpus mix is modest and cost is low → final branch returns O3."""
    p = DataProfile(
        name="forced_hybrid_o3",
        unstructured_text_fraction=0.2,
        structured_or_tabular_fraction=0.8,
        requires_exact_identifiers=0.15,
        semantic_query_ambiguity=0.35,
        cost_or_latency_pressure=0.25,
        update_cadence=UpdateCadence.STATIC,
        dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
    w = ScoringWeights.from_dict(
        {
            **DEFAULT_SCORING_WEIGHTS.to_dict(),
            "traditional_output_scale": 0.15,
            "vectorless_output_scale": 0.15,
            "hybrid_output_scale": 4.0,
            "close_margin": 0.02,
        }
    )
    r = recommend(p, w)
    assert r.recommended_approach == "hybrid"
    assert r.outcome.id == "O3_hybrid_router"
