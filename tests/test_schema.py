"""DataProfile validation and normalization."""

import pytest
from pydantic import ValidationError

from rag_recommender.schema import DataProfile, QueryPattern, UpdateCadence


def test_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        DataProfile.model_validate(
            {
                "unstructured_text_fraction": 0.5,
                "structured_or_tabular_fraction": 0.5,
                "unknown_field": True,
            }
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("unstructured_text_fraction", -0.01),
        ("unstructured_text_fraction", 1.01),
        ("structured_or_tabular_fraction", -1),
        ("requires_exact_identifiers", 2),
    ],
)
def test_bounds(field: str, value: float) -> None:
    kwargs = {
        "unstructured_text_fraction": 0.5,
        "structured_or_tabular_fraction": 0.5,
        "requires_exact_identifiers": 0.0,
        "semantic_query_ambiguity": 0.0,
        "cost_or_latency_pressure": 0.0,
        field: value,
    }
    with pytest.raises(ValidationError):
        DataProfile(**kwargs)


def test_defaults() -> None:
    p = DataProfile(
        unstructured_text_fraction=0.3,
        structured_or_tabular_fraction=0.7,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
    )
    assert p.name == "unnamed_profile"
    assert p.update_cadence == UpdateCadence.PERIODIC
    assert p.dominant_query_pattern == QueryPattern.NATURAL_LANGUAGE
    assert p.has_declarative_schema is False


def test_normalized_splits_proportionally() -> None:
    p = DataProfile(
        unstructured_text_fraction=0.6,
        structured_or_tabular_fraction=0.4,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
    )
    n = p.normalized()
    assert n.unstructured_text_fraction == pytest.approx(0.6)
    assert n.structured_or_tabular_fraction == pytest.approx(0.4)


def test_normalized_zero_sum_uses_half_half() -> None:
    p = DataProfile(
        unstructured_text_fraction=0.0,
        structured_or_tabular_fraction=0.0,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
    )
    n = p.normalized()
    assert n.unstructured_text_fraction == pytest.approx(0.5)
    assert n.structured_or_tabular_fraction == pytest.approx(0.5)


def test_enum_coercion_from_string() -> None:
    p = DataProfile.model_validate(
        {
            "unstructured_text_fraction": 1.0,
            "structured_or_tabular_fraction": 0.0,
            "requires_exact_identifiers": 0.0,
            "semantic_query_ambiguity": 0.0,
            "cost_or_latency_pressure": 0.0,
            "update_cadence": "near_realtime",
            "dominant_query_pattern": "sql_like",
        }
    )
    assert p.update_cadence == UpdateCadence.NEAR_REALTIME
    assert p.dominant_query_pattern == QueryPattern.SQL_LIKE
