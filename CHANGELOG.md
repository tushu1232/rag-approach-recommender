# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-03-26

### Added

- `DataProfile` schema and normalization for corpus/query/ops signals.
- Heuristic scoring for **traditional**, **vectorless**, and **hybrid** RAG approaches.
- Outcomes **O1–O4** with literature-backed citations (`references.py`).
- CLI: `rag-recommend` / `python -m rag_recommender` (JSON file or stdin, `--weights`).
- Calibration: `rag-calibrate` over labeled JSONL; `ScoringWeights` JSON load/save.
- Documentation: `README.md`, `docs/SELF_STUDY_GUIDE.md`, `DECISION_POLICY.md`, `RELEASING.md`.
- Test suite with pytest and coverage gate; GitHub Actions CI on push/PR.
- Release workflow: tagged builds attach sdist/wheel to GitHub Releases.

[0.1.0]: https://github.com/YOUR_GITHUB_USER_OR_ORG/rag-approach-recommender/releases/tag/v0.1.0
