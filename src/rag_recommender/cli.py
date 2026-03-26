"""CLI: JSON file or stdin -> recommendation report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rag_recommender.engine import OUTCOMES, recommend
from rag_recommender.references import all_citations
from rag_recommender.schema import DataProfile
from rag_recommender.weights import load_weights


def _profile_from_dict(d: dict) -> DataProfile:
    return DataProfile.model_validate(d)


def _result_to_dict(r) -> dict:
    return {
        "recommended_approach": r.recommended_approach,
        "confidence": r.confidence,
        "scores": r.scores,
        "outcome": {
            "id": r.outcome.id,
            "label": r.outcome.label,
            "description": r.outcome.description,
            "primary_approach": r.outcome.primary_approach,
        },
        "rationale_bullets": r.rationale_bullets,
        "citations": [
            {
                "key": c.key,
                "title": c.title,
                "authors": c.authors,
                "year": c.year,
                "venue_or_type": c.venue_or_type,
                "url": c.url,
                "takeaway": c.takeaway,
            }
            for c in r.citations
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Recommend RAG retrieval approach from a data profile (JSON)."
    )
    parser.add_argument(
        "path",
        nargs="?",
        help="Path to JSON profile; omit to read stdin",
    )
    parser.add_argument(
        "--list-outcomes",
        action="store_true",
        help="Print outcome catalog with citations and exit",
    )
    parser.add_argument(
        "--list-citations",
        action="store_true",
        help="Print full citation registry and exit",
    )
    parser.add_argument(
        "--weights",
        type=str,
        default=None,
        help="JSON file from rag-calibrate (or hand-edited) overriding default scoring weights",
    )
    args = parser.parse_args()

    if args.list_citations:
        print(json.dumps([c.__dict__ for c in all_citations()], indent=2))
        return

    if args.list_outcomes:
        payload = {
            oid: {
                **{k: v for k, v in o.__dict__.items() if k != "citation_keys"},
                "citation_keys": list(o.citation_keys),
            }
            for oid, o in OUTCOMES.items()
        }
        print(json.dumps(payload, indent=2))
        return

    if args.path:
        raw = Path(args.path).read_text(encoding="utf-8")
    else:
        raw = sys.stdin.read()
    data = json.loads(raw)
    profile = _profile_from_dict(data)
    w = load_weights(args.weights) if args.weights else None
    result = recommend(profile, w)
    print(json.dumps(_result_to_dict(result), indent=2))


if __name__ == "__main__":
    main()
