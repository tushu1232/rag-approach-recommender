# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-03-26

### Added

- Dependabot updates for **pip** and **GitHub Actions**.
- GitHub **issue templates** (bug, feature) and **pull request template**.
- `SECURITY.md`, `CONTRIBUTING.md`, and `docs/PYPI_SETUP.md` (trusted publishing guide).
- **PyPI publish** job on release tags (OIDC; gated by repository variable `PUBLISH_TO_PYPI=true`).
- Release workflow now **builds once**, uploads `dist/` as an artifact, and reuses it for GitHub Release + PyPI.

### Changed

- README badges for CI, Release, and PyPI; documented `pip install rag-approach-recommender` when published.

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

[0.1.1]: https://github.com/tushu1232/rag-approach-recommender/releases/tag/v0.1.1
[0.1.0]: https://github.com/tushu1232/rag-approach-recommender/releases/tag/v0.1.0
