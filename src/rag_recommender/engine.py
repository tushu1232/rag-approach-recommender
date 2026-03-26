"""
Recommendation engine: profile -> approach + rationale + citations.
"""

from dataclasses import dataclass, field

from rag_recommender.references import Citation, cite
from rag_recommender.schema import ApproachName, DataProfile, QueryPattern
from rag_recommender.scoring import compute_scores
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights


@dataclass
class OutcomeDefinition:
    """Stable outcome label used in reports and automation."""

    id: str
    label: str
    description: str
    primary_approach: ApproachName
    citation_keys: tuple[str, ...]


# Solid outcomes: each ties a decision surface to literature-backed rationale.
OUTCOMES: dict[str, OutcomeDefinition] = {
    "O1_dense_unstructured": OutcomeDefinition(
        id="O1_dense_unstructured",
        label="Unstructured knowledge, semantic questions → traditional (vector) RAG",
        description=(
            "Primary corpus is prose-like; users ask conceptual or paraphrased questions. "
            "Dense passage retrieval (or similar) grounds the LM with high recall on meaning."
        ),
        primary_approach="traditional",
        citation_keys=("lewis2020_rag", "khattab2020_colbert"),
    ),
    "O2_structured_deterministic": OutcomeDefinition(
        id="O2_structured_deterministic",
        label="Structured facts, exact keys → vectorless (lexical / SQL / graph) retrieval",
        description=(
            "Ground truth lives in rows, entities, or graph nodes; answers must match "
            "identifiers or aggregations. Skip embeddings for the structured path; use "
            "BM25/SQL/graph traversal for deterministic context."
        ),
        primary_approach="vectorless",
        citation_keys=("robertson2009_bm25", "liu2025_text2sql_survey"),
    ),
    "O3_hybrid_router": OutcomeDefinition(
        id="O3_hybrid_router",
        label="Mixed corpus or mixed query intents → hybrid RAG with routing",
        description=(
            "Some queries need semantic recall over docs; others need SQL/keyword precision. "
            "Implement explicit routing (or cascaded retrieval) rather than a single index."
        ),
        primary_approach="hybrid",
        citation_keys=("gao2024_survey", "singh2026_vectorless_practitioner"),
    ),
    "O4_cost_sensitive_semantic": OutcomeDefinition(
        id="O4_cost_sensitive_semantic",
        label="Semantic need under cost/update pressure → hybrid or slim vector + cache",
        description=(
            "Ambiguous queries remain, but embedding churn or latency budgets are tight. "
            "Prefer smaller embedding models, selective embedding, lexical first-stage, or "
            "hybrid with aggressive caching — not full-corpus frequent re-embedding."
        ),
        primary_approach="hybrid",
        citation_keys=("gao2024_survey", "singh2026_vectorless_practitioner"),
    ),
}


@dataclass
class RecommendationResult:
    recommended_approach: ApproachName
    confidence: float
    scores: dict[str, float]
    outcome: OutcomeDefinition
    rationale_bullets: list[str]
    citations: list[Citation] = field(default_factory=list)


def _pick_outcome(profile: DataProfile, approach: ApproachName) -> OutcomeDefinition:
    p = profile.normalized()
    if approach == "traditional":
        if p.cost_or_latency_pressure > 0.55 or _update_penalty(profile) > 0.4:
            return OUTCOMES["O4_cost_sensitive_semantic"]
        return OUTCOMES["O1_dense_unstructured"]
    if approach == "vectorless":
        return OUTCOMES["O2_structured_deterministic"]
    # hybrid default branches
    mix = min(p.unstructured_text_fraction, p.structured_or_tabular_fraction) * 2.0
    if mix > 0.45 or profile.dominant_query_pattern == QueryPattern.HYBRID_QUERIES:
        return OUTCOMES["O3_hybrid_router"]
    if p.cost_or_latency_pressure > 0.45:
        return OUTCOMES["O4_cost_sensitive_semantic"]
    return OUTCOMES["O3_hybrid_router"]


def _update_penalty(profile: DataProfile) -> float:
    from rag_recommender.scoring import _update_penalty_vector

    return _update_penalty_vector(profile)


def recommend(
    profile: DataProfile, weights: ScoringWeights | None = None
) -> RecommendationResult:
    w = weights or DEFAULT_SCORING_WEIGHTS
    s = compute_scores(profile, w)
    raw = {
        "traditional": s.traditional * w.traditional_output_scale,
        "vectorless": s.vectorless * w.vectorless_output_scale,
        "hybrid": s.hybrid * w.hybrid_output_scale,
    }
    total = raw["traditional"] + raw["vectorless"] + raw["hybrid"]
    probs = {k: v / total for k, v in raw.items()}

    ranked = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    best_k, best_p = ranked[0]
    second_p = ranked[1][1]
    margin = best_p - second_p

    approach: ApproachName
    if margin < w.close_margin and best_k != "hybrid":
        approach = "hybrid"
        confidence = 1.0 - margin * 5.0
    else:
        approach = best_k  # type: ignore[assignment]
        confidence = min(0.98, best_p + 0.15 * margin)

    outcome = _pick_outcome(profile, approach)
    bullets = _rationale_bullets(profile, approach, raw)
    citations = cite(*outcome.citation_keys)

    return RecommendationResult(
        recommended_approach=approach,
        confidence=round(confidence, 3),
        scores={k: round(v, 4) for k, v in raw.items()},
        outcome=outcome,
        rationale_bullets=bullets,
        citations=citations,
    )


def _rationale_bullets(
    profile: DataProfile, approach: ApproachName, scores: dict[str, float]
) -> list[str]:
    p = profile.normalized()
    lines: list[str] = []
    lines.append(
        f"Score split — traditional: {scores['traditional']:.2f}, "
        f"vectorless: {scores['vectorless']:.2f}, hybrid: {scores['hybrid']:.2f}."
    )
    lines.append(
        f"Corpus mix — unstructured {p.unstructured_text_fraction:.0%}, "
        f"structured {p.structured_or_tabular_fraction:.0%}."
    )
    if p.requires_exact_identifiers > 0.5:
        lines.append("High need for exact identifiers favors deterministic retrieval paths.")
    if p.semantic_query_ambiguity > 0.5:
        lines.append("High query ambiguity favors semantic/dense retrieval for recall.")
    if p.cost_or_latency_pressure > 0.5:
        lines.append("Cost/latency pressure pushes away from naive full-corpus embedding churn.")
    if approach == "hybrid":
        lines.append(
            "Hybrid: route by intent (lookup vs explore) or run parallel retrievers and fuse."
        )
    return lines
