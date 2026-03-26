"""
Calibrate scoring/decision weights from labeled profiles (JSONL).

Each line: {"profile": { ... DataProfile fields ... }, "expected_approach": "traditional"|"vectorless"|"hybrid"}
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

from rag_recommender.engine import recommend
from rag_recommender.schema import ApproachName, DataProfile
from rag_recommender.weights import DEFAULT_SCORING_WEIGHTS, ScoringWeights, save_weights


def _load_labeled(path: Path) -> list[tuple[DataProfile, ApproachName]]:
    rows: list[tuple[DataProfile, ApproachName]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        obj = json.loads(line)
        exp = obj["expected_approach"]
        if exp not in ("traditional", "vectorless", "hybrid"):
            raise ValueError(f"Line {line_no}: invalid expected_approach {exp!r}")
        rows.append((DataProfile.model_validate(obj["profile"]), exp))
    if not rows:
        raise ValueError("No labeled rows found (non-empty, non-comment lines).")
    return rows


def _accuracy(rows: list[tuple[DataProfile, ApproachName]], w: ScoringWeights) -> float:
    ok = 0
    for profile, exp in rows:
        pred = recommend(profile, w).recommended_approach
        if pred == exp:
            ok += 1
    return ok / len(rows)


def _mutate(base: ScoringWeights, rng: random.Random) -> ScoringWeights:
    d = base.to_dict()
    inner_keys = [
        "trad_unstructured",
        "trad_ambiguity",
        "vect_structured",
        "vect_exact_ids",
        "hyb_corpus_mix",
        "hyb_exact_ambiguity",
        "vect_semantic_unstruct_penalty",
        "trad_exact_struct",
    ]
    for k in inner_keys:
        d[k] *= rng.uniform(0.82, 1.18)
        d[k] = max(0.05, min(4.0, d[k]))

    d["traditional_output_scale"] *= rng.uniform(0.65, 1.45)
    d["vectorless_output_scale"] *= rng.uniform(0.65, 1.45)
    d["hybrid_output_scale"] *= rng.uniform(0.65, 1.45)
    d["close_margin"] *= rng.uniform(0.75, 1.25)
    d["close_margin"] = max(0.02, min(0.22, d["close_margin"]))

    return ScoringWeights.from_dict(d)


def calibrate(
    rows: list[tuple[DataProfile, ApproachName]],
    trials: int,
    seed: int,
    init: ScoringWeights | None = None,
) -> tuple[ScoringWeights, float]:
    rng = random.Random(seed)
    best_w = init or DEFAULT_SCORING_WEIGHTS
    best_acc = _accuracy(rows, best_w)

    for _ in range(trials):
        cand = _mutate(best_w, rng) if rng.random() < 0.85 else _mutate(DEFAULT_SCORING_WEIGHTS, rng)
        acc = _accuracy(rows, cand)
        if acc >= best_acc:
            best_acc = acc
            best_w = cand
    return best_w, best_acc


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calibrate RAG recommender weights from labeled JSONL profiles."
    )
    parser.add_argument("labeled", type=Path, help="Path to .jsonl (profile + expected_approach per line)")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("weights.calibrated.json"),
        help="Where to write calibrated weights JSON",
    )
    parser.add_argument("--trials", type=int, default=4000, help="Random search iterations")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--init",
        type=Path,
        default=None,
        help="Optional JSON weights to start search from (instead of last best only)",
    )
    args = parser.parse_args()

    rows = _load_labeled(args.labeled)
    from rag_recommender.weights import load_weights

    starters: list[ScoringWeights] = [DEFAULT_SCORING_WEIGHTS]
    if args.init:
        starters.append(load_weights(args.init))
    best_w = max(starters, key=lambda w: _accuracy(rows, w))
    best_acc = _accuracy(rows, best_w)

    tuned_w, tuned_acc = calibrate(rows, trials=args.trials, seed=args.seed, init=best_w)
    best_w, best_acc = tuned_w, tuned_acc
    save_weights(best_w, args.output)

    report = {
        "labeled_path": str(args.labeled),
        "n_examples": len(rows),
        "accuracy": round(best_acc, 4),
        "trials": args.trials,
        "seed": args.seed,
        "output": str(args.output),
    }
    print(json.dumps(report, indent=2))
    if best_acc < 1.0:
        print(
            "\nNote: accuracy < 1.0 means labels disagree with the heuristic surface; "
            "add examples, adjust labels, or increase --trials.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
