# Release checklist

## Preconditions

1. **Tests and coverage** (required):

   ```bash
   python -m pip install -e ".[dev]"
   python -m pytest tests --cov=rag_recommender --cov-report=term-missing -q
   ```

   Coverage is enforced via `[tool.coverage.report] fail_under` in `pyproject.toml` (currently **88%**). The suite is expected to sit well above that when run locally.

2. **CLI / entrypoints** (covered by tests): `python -m rag_recommender`, `python -m rag_recommender.calibrate`, plus installed `rag-recommend` / `rag-calibrate` when `PATH` includes the scripts directory.

3. **Version and metadata**: bump `version` in `pyproject.toml`, confirm `readme`, `requires-python`, and dependency pins still match intent.

4. **Changelog** (optional but recommended): document user-visible behavior changes since the last tag.

5. **Build smoke test**:

   ```bash
   python -m pip install build
   python -m build
   ```

## Tagging

After the checklist passes on a clean `main` (or release branch), create an annotated tag aligned with `pyproject.toml` version and publish artifacts or `twine upload` as appropriate for your distribution channel.
