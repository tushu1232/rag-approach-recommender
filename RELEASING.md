# Release checklist

## Preconditions

1. **Tests and coverage** (required):

   ```bash
   python -m pip install -e ".[dev]"
   python -m pytest tests --cov=rag_recommender --cov-report=term-missing -q
   ```

   Coverage is enforced via `[tool.coverage.report] fail_under` in `pyproject.toml` (currently **88%**).

2. **CLI / entrypoints** (covered by tests): `python -m rag_recommender`, `python -m rag_recommender.calibrate`, plus `rag-recommend` / `rag-calibrate` when scripts are on `PATH`.

3. **Version and metadata**: bump `version` in `pyproject.toml`, confirm `readme`, `requires-python`, and dependencies.

4. **Changelog**: add a section for the new version in `CHANGELOG.md` with the correct GitHub compare/release links.

5. **Build smoke test**:

   ```bash
   python -m pip install build
   python -m build
   ```

## Tagging and automation

1. Commit version + changelog on `main` and push.
2. Create an **annotated tag** that matches the version:

   ```bash
   git tag -a v0.1.1 -m "Release v0.1.1"
   git push origin v0.1.1
   ```

3. **GitHub Actions** (`.github/workflows/release.yml`):

   - Runs tests, builds **sdist/wheel**, creates a **GitHub Release** with artifacts.
   - **PyPI**: only if **`PUBLISH_TO_PYPI`** repository variable is **`true`** and [trusted publishing](docs/PYPI_SETUP.md) is configured.

## Repository hygiene (maintainers)

- **Branch protection** on `main`: require CI checks before merge — see [docs/GITHUB_SETUP.md](docs/GITHUB_SETUP.md).
- **Dependabot**: merge or adjust weekly dependency PRs.
- **Security**: use [SECURITY.md](SECURITY.md) for reporting; enable **Private vulnerability reporting** in repo settings if desired.

## PyPI first-time setup

See **[docs/PYPI_SETUP.md](docs/PYPI_SETUP.md)** for PyPI trusted publisher + GitHub environment **`pypi`** + variable **`PUBLISH_TO_PYPI=true`**.
