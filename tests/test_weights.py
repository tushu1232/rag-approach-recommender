"""ScoringWeights serialization and load/save."""

import json
from pathlib import Path

import pytest

from rag_recommender.weights import (
    DEFAULT_SCORING_WEIGHTS,
    ScoringWeights,
    load_weights,
    save_weights,
)


def test_default_has_expected_close_margin() -> None:
    assert DEFAULT_SCORING_WEIGHTS.close_margin == pytest.approx(0.08)


def test_to_dict_roundtrip() -> None:
    w = DEFAULT_SCORING_WEIGHTS
    d = w.to_dict()
    restored = ScoringWeights.from_dict(d)
    assert restored == w


def test_from_dict_partial_override() -> None:
    base = DEFAULT_SCORING_WEIGHTS.to_dict()
    base["close_margin"] = 0.15
    base["trad_unstructured"] = 2.0
    w = ScoringWeights.from_dict(base)
    assert w.close_margin == pytest.approx(0.15)
    assert w.trad_unstructured == pytest.approx(2.0)
    assert w.trad_ambiguity == pytest.approx(DEFAULT_SCORING_WEIGHTS.trad_ambiguity)


def test_from_dict_ignores_unknown_keys() -> None:
    w = ScoringWeights.from_dict({"close_margin": 0.11, "not_a_field": 999})
    assert w.close_margin == pytest.approx(0.11)


def test_save_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "w.json"
    w = ScoringWeights.from_dict({**DEFAULT_SCORING_WEIGHTS.to_dict(), "hybrid_output_scale": 1.25})
    save_weights(w, path)
    loaded = load_weights(path)
    assert loaded == w
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["hybrid_output_scale"] == pytest.approx(1.25)
