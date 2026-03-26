"""Calibration helpers and labeled JSONL loading."""

from pathlib import Path

import pytest

from rag_recommender.calibrate import _accuracy, _load_labeled, calibrate
from rag_recommender.engine import recommend
from rag_recommender.schema import DataProfile, QueryPattern, UpdateCadence
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights


def test_load_labeled_skips_comments_and_blank(tmp_path: Path) -> None:
    p = tmp_path / "t.jsonl"
    p.write_text(
        "# comment\n\n"
        '{"profile": {"unstructured_text_fraction": 1, "structured_or_tabular_fraction": 0, '
        '"requires_exact_identifiers": 0, "semantic_query_ambiguity": 0.8, '
        '"cost_or_latency_pressure": 0, "dominant_query_pattern": "natural_language"}, '
        '"expected_approach": "traditional"}\n',
        encoding="utf-8",
    )
    rows = _load_labeled(p)
    assert len(rows) == 1
    prof, exp = rows[0]
    assert exp == "traditional"
    assert isinstance(prof, DataProfile)


def test_load_labeled_invalid_approach(tmp_path: Path) -> None:
    p = tmp_path / "bad.jsonl"
    p.write_text(
        '{"profile": {"unstructured_text_fraction": 1, "structured_or_tabular_fraction": 0, '
        '"requires_exact_identifiers": 0, "semantic_query_ambiguity": 0, '
        '"cost_or_latency_pressure": 0}, "expected_approach": "banana"}\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="invalid expected_approach"):
        _load_labeled(p)


def test_load_labeled_empty(tmp_path: Path) -> None:
    p = tmp_path / "empty.jsonl"
    p.write_text("# only comment\n", encoding="utf-8")
    with pytest.raises(ValueError, match="No labeled rows"):
        _load_labeled(p)


def test_accuracy_perfect_on_defaults() -> None:
    rows = [
        (
            DataProfile(
                name="a",
                unstructured_text_fraction=0.92,
                structured_or_tabular_fraction=0.08,
                requires_exact_identifiers=0.2,
                semantic_query_ambiguity=0.78,
                cost_or_latency_pressure=0.25,
                dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
            ),
            "traditional",
        ),
        (
            DataProfile(
                name="b",
                unstructured_text_fraction=0.15,
                structured_or_tabular_fraction=0.85,
                requires_exact_identifiers=0.92,
                semantic_query_ambiguity=0.22,
                cost_or_latency_pressure=0.55,
                update_cadence=UpdateCadence.NEAR_REALTIME,
                dominant_query_pattern=QueryPattern.SQL_LIKE,
                has_declarative_schema=True,
                has_graph_or_relational_links=True,
            ),
            "vectorless",
        ),
    ]
    assert _accuracy(rows, DEFAULT_SCORING_WEIGHTS) == 1.0


def test_calibrate_deterministic_seed() -> None:
    rows = [
        (
            DataProfile(
                name="x",
                unstructured_text_fraction=1.0,
                structured_or_tabular_fraction=0.0,
                requires_exact_identifiers=0.0,
                semantic_query_ambiguity=0.9,
                cost_or_latency_pressure=0.0,
                dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
            ),
            "traditional",
        ),
    ]
    w1, a1 = calibrate(rows, trials=50, seed=123, init=DEFAULT_SCORING_WEIGHTS)
    w2, a2 = calibrate(rows, trials=50, seed=123, init=DEFAULT_SCORING_WEIGHTS)
    assert a1 == a2
    assert w1.to_dict() == w2.to_dict()


def test_recommend_uses_custom_weights_from_calibration_path(tmp_path: Path) -> None:
    p = DataProfile(
        name="force_vect",
        unstructured_text_fraction=0.5,
        structured_or_tabular_fraction=0.5,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
        dominant_query_pattern=QueryPattern.NATURAL_LANGUAGE,
    )
    assert recommend(p).recommended_approach != "vectorless"
    w = ScoringWeights.from_dict(
        {
            **DEFAULT_SCORING_WEIGHTS.to_dict(),
            "trad_unstructured": 0.01,
            "vect_structured": 8.0,
            "vect_exact_ids": 8.0,
            "hyb_corpus_mix": 0.01,
        }
    )
    path = tmp_path / "w.json"
    from rag_recommender.weights import save_weights

    save_weights(w, path)
    from rag_recommender.weights import load_weights

    loaded = load_weights(path)
    assert recommend(p, loaded).recommended_approach == "vectorless"
