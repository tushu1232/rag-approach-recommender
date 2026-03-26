# Contributing

Thanks for your interest in improving **rag-approach-recommender**.

## Git identity (one-time on your machine)

Use a real name and email so commits are attributable:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

(Or set `user.name` / `user.email` only in this repository.)

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest tests --cov=rag_recommender --cov-report=term-missing -q
```

## Pull requests

1. Fork the repository and create a branch from `main`.  
2. Make focused changes; match existing style and avoid unrelated refactors.  
3. Ensure tests and coverage gate pass (see `pyproject.toml` `fail_under`).  
4. Open a PR using the template; describe **what** and **why**.

## Project layout

- `src/rag_recommender/` — library and CLIs  
- `tests/` — pytest suite  
- `docs/` — self-study and setup guides  
- `.github/workflows/` — CI and release automation  

## Code of conduct

Be respectful and constructive in issues and PRs. For security-sensitive matters, see [SECURITY.md](SECURITY.md).
