"""Configurable scoring and decision policy weights (defaults + JSON load/save)."""

from __future__ import annotations

import json
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any


@dataclass
class ScoringWeights:
    """All coefficients used by `compute_scores` plus output scales and tie margin."""

    trad_unstructured: float = 1.2
    trad_ambiguity: float = 1.0
    trad_multilingual: float = 0.5
    trad_natural_language: float = 0.4
    trad_hybrid_pattern: float = 0.2
    trad_update_penalty: float = 0.6
    trad_cost_pressure: float = 0.35
    trad_exact_struct: float = 0.25

    vect_structured: float = 1.3
    vect_exact_ids: float = 1.0
    vect_schema: float = 0.5
    vect_graph: float = 0.45
    vect_sql_pattern: float = 0.5
    vect_keyword_pattern: float = 0.35
    vect_cost_pressure: float = 0.55
    vect_update_penalty: float = 0.45
    vect_semantic_unstruct_penalty: float = 0.5

    hyb_corpus_mix: float = 0.9
    hyb_hybrid_pattern: float = 0.7
    hyb_exact_ambiguity: float = 0.5
    hyb_schema_unstructured: float = 0.35
    hyb_graph: float = 0.25

    score_floor: float = 0.05
    score_ceiling: float = 3.5

    traditional_output_scale: float = 1.0
    vectorless_output_scale: float = 1.0
    hybrid_output_scale: float = 1.0
    close_margin: float = 0.08

    def to_dict(self) -> dict[str, float]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ScoringWeights:
        known = {f.name for f in fields(cls)}
        kwargs = {k: float(v) for k, v in d.items() if k in known}
        base = cls()
        return cls(**{**base.to_dict(), **kwargs})


DEFAULT_SCORING_WEIGHTS = ScoringWeights()


def load_weights(path: str | Path) -> ScoringWeights:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return ScoringWeights.from_dict(raw)


def save_weights(weights: ScoringWeights, path: str | Path) -> None:
    Path(path).write_text(
        json.dumps(weights.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
