# RAG approach recommender

[![CI](https://github.com/tushu1232/rag-approach-recommender/actions/workflows/ci.yml/badge.svg)](https://github.com/tushu1232/rag-approach-recommender/actions/workflows/ci.yml)
[![Release](https://github.com/tushu1232/rag-approach-recommender/actions/workflows/release.yml/badge.svg)](https://github.com/tushu1232/rag-approach-recommender/actions/workflows/release.yml)
[![PyPI](https://img.shields.io/pypi/v/rag-approach-recommender)](https://pypi.org/project/rag-approach-recommender/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Takes **input data-point signals** that describe your corpus and query stream (structure vs prose, exact-ID needs, ambiguity, cost pressure, update cadence, query patterns, schema/graph availability). It scores **traditional (vector)**, **vectorless** (lexical / SQL / graph-style deterministic retrieval), and **hybrid**, then returns a **named outcome** with **citations**.

This is a **transparent heuristic engine** (not ML-trained): coefficients live in [`src/rag_recommender/weights.py`](src/rag_recommender/weights.py) and are applied in [`scoring.py`](src/rag_recommender/scoring.py) and [`engine.py`](src/rag_recommender/engine.py).

**Decision policy diagram:** see [DECISION_POLICY.md](DECISION_POLICY.md) (Mermaid: score → tie-break → outcome O1–O4).

**In-depth self-study:** [docs/SELF_STUDY_GUIDE.md](docs/SELF_STUDY_GUIDE.md) walks through concepts, every `DataProfile` field, scoring math, outcomes O1–O4, weights, calibration, worked examples, and study exercises.

**GitHub / first release:** [docs/GITHUB_SETUP.md](docs/GITHUB_SETUP.md) — remote repo, `main`, version tags, CI + Release workflows.

**PyPI publishing:** [docs/PYPI_SETUP.md](docs/PYPI_SETUP.md) — trusted publishing and the `PUBLISH_TO_PYPI` repository variable.

**Contributing / security:** [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)

## Install

From [PyPI](https://pypi.org/project/rag-approach-recommender/) (after the first successful publish):

```bash
pip install rag-approach-recommender
```

From a git checkout (editable, for development):

```bash
cd rag-approach-recommender
pip install -e ".[dev]"
```

## Usage

```bash
rag-recommend examples/profile_docs_kb.json
rag-recommend examples/profile_erp_sql.json
rag-recommend examples/profile_mixed_hybrid.json
```

If the `rag-recommend` script is not on your `PATH` (common on Windows), from the repo root:

```bash
set PYTHONPATH=src
python -m rag_recommender examples/profile_docs_kb.json
```

JSON schema: see `DataProfile` in `src/rag_recommender/schema.py`.

```bash
rag-recommend --list-outcomes
rag-recommend --list-citations
```

### Custom weights (after calibration)

```bash
rag-recommend examples/profile_erp_sql.json --weights weights.calibrated.json
```

### Calibrate from labeled profiles

Each line in the JSONL is one object: `{"profile": { ... }, "expected_approach": "traditional"|"vectorless"|"hybrid"}`. Lines starting with `#` are comments.

```bash
rag-calibrate examples/labeled_profiles.jsonl -o weights.calibrated.json --trials 6000 --seed 42
```

On Windows if scripts are not on `PATH`:

```bash
set PYTHONPATH=src
python -m rag_recommender.calibrate examples/labeled_profiles.jsonl -o weights.calibrated.json
```

The search is **stochastic hill-climbing** over `ScoringWeights` (inner coefficients, per-family output scales, and `close_margin`). Start from `--init weights.json` to refine an existing file. **Accuracy on labels ≠ production quality**—use retrieval benchmarks on your corpus when possible.

## Solid outcomes (decision labels)

| ID | When it fires (summary) | Primary approach | Supporting citations |
|----|-------------------------|------------------|----------------------|
| `O1_dense_unstructured` | Mostly unstructured docs; conceptual NL questions; moderate embedding cost | Traditional | [Lewis et al. 2020](https://arxiv.org/abs/2005.11401), [Khattab & Zaharia 2020](https://arxiv.org/abs/2004.12832) |
| `O2_structured_deterministic` | Tabular/graph data; exact IDs; SQL-like or keyword lookups; schema available | Vectorless | [Robertson & Zaragoza 2009](https://dl.acm.org/doi/10.1561/1500000019), [Liu et al. Text-to-SQL survey](https://arxiv.org/abs/2408.05109) |
| `O3_hybrid_router` | Mixed corpus and/or mixed query intents; need both precision and semantic recall | Hybrid | [Gao et al. survey](https://arxiv.org/abs/2312.10997), [Practitioner hybrid framing](https://www.linkedin.com/posts/sarbjithanjra_futuristic-ai-rag-share-7442033209401339904-yNmp) |
| `O4_cost_sensitive_semantic` | Semantic ambiguity remains but embedding churn, latency, or cost is high | Hybrid (slim vector + lexical/SQL/cache) | [Gao et al. survey](https://arxiv.org/abs/2312.10997), [Practitioner hybrid framing](https://www.linkedin.com/posts/sarbjithanjra_futuristic-ai-rag-share-7442033209401339904-yNmp) |

**Note:** Outcome selection uses the winning family plus your profile (e.g. high update/cost pressure can map a “traditional” win to `O4` to flag operational constraints).

## Disclaimer

Heuristics encode common production tradeoffs; your domain may need calibration (`weights.py` / `rag-calibrate`). Citations justify *families* of techniques, not a guarantee that one embedding model or SQL stack fits without measurement.

## Tests and releases

```bash
pip install -e ".[dev]"
pytest tests --cov=rag_recommender --cov-report=term-missing -q
```

See [RELEASING.md](RELEASING.md) for the pre-release checklist and [docs/PROJECT_CHECKLIST.md](docs/PROJECT_CHECKLIST.md) for a full maintainer “all boxes” list. CI runs on push/PR (`.github/workflows/ci.yml`).

## License

[MIT](LICENSE)
