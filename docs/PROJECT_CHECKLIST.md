# Project checklist

Use this as a **maintainer sanity list**. Items marked done are reflected in the repository today.

## Product & code

- [x] Core recommender (`DataProfile` → scores → approach → outcomes O1–O4 + citations)
- [x] CLI (`rag-recommend`, `rag-calibrate`) and Python API
- [x] Calibration (`ScoringWeights` JSON, labeled JSONL)
- [x] Tests with coverage gate (`pytest`, `fail_under` in `pyproject.toml`)
- [x] `LICENSE` (MIT) aligned with README

## Documentation

- [x] `README.md` (install, usage, outcomes, tests)
- [x] `docs/SELF_STUDY_GUIDE.md`
- [x] `DECISION_POLICY.md`
- [x] `docs/GITHUB_SETUP.md` (CI, tags, branch protection)
- [x] `docs/PYPI_SETUP.md`
- [x] `RELEASING.md`
- [x] `CHANGELOG.md` with version links

## Automation & repo hygiene

- [x] CI workflow (`.github/workflows/ci.yml`)
- [x] Release workflow: test → build artifact → GitHub Release + optional PyPI
- [x] Dependabot (pip + GitHub Actions)
- [x] Issue templates (bug, feature) + `config.yml`
- [x] Pull request template
- [x] `SECURITY.md`
- [x] `CONTRIBUTING.md` (incl. git `user.name` / `user.email` guidance)

## One-time actions (your account / GitHub / PyPI)

These cannot be committed; do them when you are ready:

- [ ] **Git:** `git config --global user.name` and `user.email` (see CONTRIBUTING.md)
- [ ] **GitHub:** branch protection on `main` + required CI checks ([GITHUB_SETUP.md](GITHUB_SETUP.md))
- [ ] **PyPI:** trusted publisher + environment `pypi` + variable `PUBLISH_TO_PYPI=true` ([PYPI_SETUP.md](PYPI_SETUP.md))
- [ ] **Release:** push tag matching `pyproject.toml` (e.g. `v0.1.1` for version `0.1.1`)

## After transferring or renaming the GitHub repo

- [ ] Update `README.md` badges and any `tushu1232/...` URLs (CHANGELOG, issue template security link, etc.)
