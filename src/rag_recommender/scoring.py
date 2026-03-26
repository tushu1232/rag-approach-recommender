"""Heuristic scores mapping data-profile signals to retrieval families."""

from dataclasses import dataclass

from rag_recommender.schema import DataProfile, UpdateCadence, QueryPattern
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights


@dataclass
class ApproachScores:
    traditional: float
    vectorless: float
    hybrid: float


def _update_penalty_vector(profile: DataProfile) -> float:
    """Higher when frequent updates make full re-embedding expensive."""
    m = {
        UpdateCadence.STATIC: 0.0,
        UpdateCadence.PERIODIC: 0.15,
        UpdateCadence.FREQUENT: 0.35,
        UpdateCadence.NEAR_REALTIME: 0.55,
    }
    return m[profile.update_cadence]


def compute_scores(
    profile: DataProfile, weights: ScoringWeights | None = None
) -> ApproachScores:
    w = weights or DEFAULT_SCORING_WEIGHTS
    p = profile.normalized()

    trad = (
        w.trad_unstructured * p.unstructured_text_fraction
        + w.trad_ambiguity * p.semantic_query_ambiguity
        + w.trad_multilingual * (1.0 if p.multilingual_or_noisy_text else 0.0)
        + w.trad_natural_language
        * (1.0 if p.dominant_query_pattern == QueryPattern.NATURAL_LANGUAGE else 0.0)
        + w.trad_hybrid_pattern
        * (1.0 if p.dominant_query_pattern == QueryPattern.HYBRID_QUERIES else 0.0)
    )
    trad -= w.trad_update_penalty * _update_penalty_vector(p)
    trad -= w.trad_cost_pressure * p.cost_or_latency_pressure
    trad -= w.trad_exact_struct * p.requires_exact_identifiers * p.structured_or_tabular_fraction

    vect = (
        w.vect_structured * p.structured_or_tabular_fraction
        + w.vect_exact_ids * p.requires_exact_identifiers
        + w.vect_schema * (1.0 if p.has_declarative_schema else 0.0)
        + w.vect_graph * (1.0 if p.has_graph_or_relational_links else 0.0)
        + w.vect_sql_pattern
        * (1.0 if p.dominant_query_pattern == QueryPattern.SQL_LIKE else 0.0)
        + w.vect_keyword_pattern
        * (1.0 if p.dominant_query_pattern == QueryPattern.KEYWORD else 0.0)
        + w.vect_cost_pressure * p.cost_or_latency_pressure
        + w.vect_update_penalty * _update_penalty_vector(p)
    )
    vect -= (
        w.vect_semantic_unstruct_penalty
        * p.semantic_query_ambiguity
        * p.unstructured_text_fraction
    )

    mix = min(p.unstructured_text_fraction, p.structured_or_tabular_fraction) * 2.0
    hyb = (
        w.hyb_corpus_mix * mix
        + w.hyb_hybrid_pattern
        * (1.0 if p.dominant_query_pattern == QueryPattern.HYBRID_QUERIES else 0.0)
        + w.hyb_exact_ambiguity * p.requires_exact_identifiers * p.semantic_query_ambiguity
        + w.hyb_schema_unstructured
        * (1.0 if p.has_declarative_schema and p.unstructured_text_fraction > 0.25 else 0.0)
        + w.hyb_graph * (1.0 if p.has_graph_or_relational_links else 0.0)
    )

    lo, hi = w.score_floor, w.score_ceiling

    def clamp(x: float) -> float:
        return max(lo, min(hi, x))

    return ApproachScores(
        traditional=clamp(trad),
        vectorless=clamp(vect),
        hybrid=clamp(hyb),
    )
