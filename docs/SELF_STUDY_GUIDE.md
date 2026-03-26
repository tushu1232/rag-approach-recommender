# RAG Approach Recommender — Self-study guide

This document is for **self-paced learning**: it explains *what* the project does, *why* each design choice exists, and *how* data flows through the code. After reading it, you should be able to fill out a `DataProfile`, interpret a recommendation, tune weights safely, and know where to look in the source tree.

---

## 1. Learning goals

By the end of this guide, you should be able to:

1. **Explain** the difference between **traditional (vector)**, **vectorless**, and **hybrid** retrieval in the sense this tool uses.
2. **Map** real-world systems (wikis, ERPs, support portals) onto the numeric fields of `DataProfile`.
3. **Trace** a profile through **normalization → scoring → scaling → tie-break → outcome (O1–O4) → citations**.
4. **Adjust** `ScoringWeights` or run **calibration** from labeled examples without breaking invariants.
5. **Recognize** what this engine **does not** do (no embedding quality, no benchmark metrics) and what to do instead.

---

## 2. Background: three retrieval “families”

Retrieval-Augmented Generation (RAG) usually means: **retrieve context**, then **generate** an answer conditioned on that context. This project classifies *how* you should retrieve into three coarse families:

| Family | Typical mechanisms | Strengths | Weaknesses |
|--------|-------------------|-----------|------------|
| **Traditional** | Chunking, **embeddings**, vector ANN search, dense passage retrievers | Semantic recall, paraphrase tolerance | Embedding cost, re-indexing, latency, approximate search |
| **Vectorless** | **BM25**/keyword, **SQL**, **graph** traversals, structured filters | Deterministic, good for IDs and tables | Weaker fuzzy “meaning” match on free text |
| **Hybrid** | Combine families: routers, parallel retrievers, fusion (e.g. RRF), cascades | Precision + recall when corpus and intents are mixed | More moving parts: routing, ops, evaluation |

The tool does **not** pick a specific database or embedding model. It recommends a **strategy** you still have to implement and measure.

---

## 3. What this project actually is

**rag-approach-recommender** is a **transparent rules engine**:

- **Input:** a JSON object (`DataProfile`) describing your **corpus shape**, **query style**, **constraints** (cost, update cadence), and **infrastructure hints** (schema, graph).
- **Output:** a **recommended approach** (`traditional` | `vectorless` | `hybrid`), a **numeric confidence**, **three internal scores**, a **named outcome** (O1–O4) with **human-readable rationale**, and **academic/practitioner citations**.

There is **no trained neural network** inside the recommender. All logic is explicit arithmetic and `if` branches you can audit in Python.

---

## 4. Repository map

| Path | Role |
|------|------|
| `src/rag_recommender/schema.py` | `DataProfile`, enums, validation |
| `src/rag_recommender/weights.py` | `ScoringWeights`, JSON load/save |
| `src/rag_recommender/scoring.py` | `compute_scores` → three raw scores |
| `src/rag_recommender/engine.py` | `recommend`, outcomes O1–O4, rationale, `cite()` |
| `src/rag_recommender/references.py` | Citation registry |
| `src/rag_recommender/cli.py` | `rag-recommend` / `python -m rag_recommender` |
| `src/rag_recommender/calibrate.py` | `rag-calibrate` / labeled JSONL tuning |
| `examples/*.json` | Example profiles |
| `examples/labeled_profiles.jsonl` | Example calibration labels |
| `tests/` | Pytest suite (behavior + CLI + coverage gate) |
| `DECISION_POLICY.md` | Short Mermaid diagrams of the policy |
| `RELEASING.md` | Release checklist |

---

## 5. The input model: `DataProfile` in depth

Defined in `schema.py`. Pydantic validates types and ranges; unknown keys are **forbidden** (`extra: "forbid"`).

### 5.1 Corpus split

- **`unstructured_text_fraction`** (0–1): prose, PDFs, tickets as text, wiki pages, etc.
- **`structured_or_tabular_fraction`** (0–1): rows in databases, spreadsheets, metrics tables, entities with stable keys.

These two numbers are **not required to sum to 1** in the file. Before scoring, `normalized()` **rescales** them so they form a partition of the corpus mix:

- If \(u + s > 0\): replace \((u, s)\) with \(\left(\frac{u}{u+s}, \frac{s}{u+s}\right)\).
- If \(u + s \leq 0\) (both zero): use \((0.5, 0.5)\) to avoid division by zero.

**Self-study question:** If someone enters `0.9` and `0.9`, what happens? **Answer:** They become \(0.5, 0.5\) each — the model treats them as “equal mix” after normalization.

### 5.2 Query and answer requirements

- **`requires_exact_identifiers`** (0–1): How often answers must match **exact** IDs, SKUs, policy numbers, legal clause references, etc. High values push toward **vectorless** (deterministic lookup).
- **`semantic_query_ambiguity`** (0–1): How **vague** or conceptual user questions are. High values push toward **traditional** (semantic recall). They also interact with **hybrid** via a cross term (see §6.3).

### 5.3 Operational pressure

- **`cost_or_latency_pressure`** (0–1): Sensitivity to **embedding cost**, **index size**, **tail latency**. High values **penalize** the traditional score and **boost** the vectorless score; they also influence **outcome** O4 (§7.2).
- **`update_cadence`**: `static` → `periodic` → `frequent` → `near_realtime`. Mapped to a numeric **update penalty** used inside scoring (and in outcome logic for “traditional”):

  | Cadence | Penalty (used in formulas) |
  |---------|----------------------------|
  | `static` | 0.0 |
  | `periodic` | 0.15 |
  | `frequent` | 0.35 |
  | `near_realtime` | 0.55 |

  **Interpretation:** faster-changing data makes **full re-embedding** more painful, so traditional retrieval is penalized and vectorless is boosted (structured paths often cheaper to refresh).

### 5.4 Query pattern (categorical)

**`dominant_query_pattern`**:

- `natural_language`: conversational questions → boosts **traditional**.
- `keyword`: short keyword lookups → boosts **vectorless**.
- `sql_like`: questions that map to filters/joins/aggregations → boosts **vectorless**.
- `hybrid_queries`: mixed intents in one product → boosts **traditional** (slightly), **vectorless** (via SQL/keyword if selected), and especially **hybrid**.

### 5.5 Infrastructure hints (booleans)

- **`has_declarative_schema`**: You can run **SQL** or structured APIs against a known schema → boosts **vectorless** and, when unstructured share is nontrivial, **hybrid**.
- **`has_graph_or_relational_links`**: FKs or a **knowledge graph** → boosts **vectorless** and **hybrid**.
- **`multilingual_or_noisy_text`**: Cross-language or OCR noise → boosts **traditional** (semantic models often help more than pure lexical match here).

### 5.6 Optional metadata

- **`name`**: label for logs and reports (default `unnamed_profile`).

---

## 6. Scoring: how the three numbers are computed

Implementation: `scoring.py`, coefficients: `weights.py` (`ScoringWeights`).

### 6.1 Shared preprocessing

1. `p = profile.normalized()` — corpus fractions rescaled (§5.1).
2. `update_penalty = _update_penalty_vector(p)` — table in §5.3.

### 6.2 Traditional score (vector-friendly)

**Positive terms** (weighted sums; default weights shown conceptually, actual names in `ScoringWeights`):

- Unstructured share × `trad_unstructured`
- Semantic ambiguity × `trad_ambiguity`
- Multilingual flag × `trad_multilingual`
- Natural-language pattern × `trad_natural_language`
- Hybrid-query pattern × `trad_hybrid_pattern`

**Negative terms:**

- `trad_update_penalty` × update_penalty
- `trad_cost_pressure` × cost_or_latency_pressure
- `trad_exact_struct` × requires_exact_identifiers × structured_or_tabular_fraction  
  (exact-ID work **on structured** data pulls you away from “pure doc embedding”.)

Then the score is **clamped** to `[score_floor, score_ceiling]` (defaults 0.05 … 3.5).

### 6.3 Vectorless score (structured / lexical / SQL)

**Positive terms:**

- Structured share × `vect_structured`
- Exact identifiers × `vect_exact_ids`
- Schema / graph flags × `vect_schema`, `vect_graph`
- SQL-like / keyword patterns × `vect_sql_pattern`, `vect_keyword_pattern`
- Cost pressure × `vect_cost_pressure`
- Update penalty × `vect_update_penalty`

**Negative term (soft brake):**

- `vect_semantic_unstruct_penalty` × semantic_query_ambiguity × unstructured_text_fraction  
  If users ask **fuzzy** questions over **lots of prose**, pure vectorless retrieval may underperform; this term pulls the vectorless score down.

Clamp again.

### 6.4 Hybrid score

Define **mix** = `min(unstructured, structured) * 2`. When both modalities are substantial, mix is large (max 1.0 when the split is 50/50).

**Terms:**

- mix × `hyb_corpus_mix`
- Hybrid-query pattern × `hyb_hybrid_pattern`
- requires_exact_identifiers × semantic_query_ambiguity × `hyb_exact_ambiguity`  
  (You need **both** precision and “fuzzy” understanding → hybrid signal.)
- Schema present and unstructured > 0.25 × `hyb_schema_unstructured`
- Graph flag × `hyb_graph`

Clamp again.

### 6.5 Mental model

Think of three **competing hypotheses**:

- “This is a **doc QA** problem.” → traditional high.
- “This is a **database / keyword** problem.” → vectorless high.
- “This is **both** or **intent-mixed**.” → hybrid high.

The weights encode **prior** beliefs; your job is to align them with your domain or **calibrate** (§8).

---

## 7. Decision layer: from scores to a recommendation

Implemented in `engine.py` as `recommend(profile, weights=None)`.

### 7.1 Output scaling (calibration knobs)

Raw clamped scores are multiplied:

- `traditional_output_scale`
- `vectorless_output_scale`
- `hybrid_output_scale`

These default to `1.0`. They exist so you can **rebalance** the three families without rewriting every inner coefficient—useful after calibration or A/B tuning.

### 7.2 Pseudo-probabilities

Let \(T, V, H\) be the scaled scores. Compute:

\[
P(\text{traditional}) = \frac{T}{T+V+H}, \quad
P(\text{vectorless}) = \frac{V}{T+V+H}, \quad
P(\text{hybrid}) = \frac{H}{T+V+H}.
\]

These are **not** true probabilities; they are a **normalization** for ranking and confidence heuristics.

### 7.3 Tie-break and `close_margin`

Let the **top** family be `best_k` with share `best_p`, and the **second** family have share `second_p`. Define **margin** = `best_p - second_p`.

- If **margin < close_margin** (default `0.08`) **and** `best_k` is **not** `hybrid`, the engine **forces** `hybrid`.  
  **Rationale:** when two families are nearly tied, a **single-index** choice is brittle; hybrid (routing or fusion) is the conservative architectural recommendation.

**Confidence:**

- Forced hybrid: `confidence = 1.0 - margin * 5.0` (capped implicitly by construction).
- Otherwise: `confidence = min(0.98, best_p + 0.15 * margin)`.

### 7.4 Outcomes O1–O4 (documentation labels + citations)

The **recommended approach** is only the first headline. **`_pick_outcome`** adds a **richer outcome** for reporting:

```mermaid
flowchart TD
  A[Approach] --> T{traditional?}
  T -->|yes| C{cost > 0.55 OR update_penalty > 0.4?}
  C -->|yes| O4a[O4 cost-sensitive semantic]
  C -->|no| O1[O1 dense unstructured]
  T -->|vectorless| O2[O2 structured deterministic]
  T -->|hybrid| H{mix > 0.45 OR hybrid_queries?}
  H -->|yes| O3[O3 hybrid router]
  H -->|no| D{cost > 0.45?}
  D -->|yes| O4b[O4 cost-sensitive semantic]
  D -->|no| O3b[O3 hybrid router]
```

**Thresholds (hard-coded today):**

- **O4** for traditional winners when `cost_or_latency_pressure > 0.55` **or** update penalty `> 0.4` (i.e. `frequent` or `near_realtime`).
- **O4** for hybrid winners when corpus mix is **not** “strongly mixed” and `dominant_query_pattern` is **not** `hybrid_queries`, but **cost > 0.45**.

**Outcome → citations:** each outcome stores `citation_keys`; `references.cite()` resolves them to full `Citation` objects (title, URL, takeaway).

| ID | Primary approach | Typical reading |
|----|------------------|-----------------|
| **O1** | traditional | Classic dense/doc RAG fits; cost/update OK |
| **O2** | vectorless | Structured ground truth; SQL/BM25/graph |
| **O3** | hybrid | Mixed corpus or mixed intents → route/fuse |
| **O4** | hybrid (label) | Semantic need remains but **cost/update** pressure → slim vector, cache, lexical first stage, selective embedding |

---

## 8. Weights, JSON, and calibration

### 8.1 `ScoringWeights`

All inner coefficients (`trad_*`, `vect_*`, `hyb_*`), `score_floor` / `score_ceiling`, output scales, and `close_margin` live in one dataclass (`weights.py`). **`from_dict`** merges any subset of keys onto defaults—handy for hand-edited JSON.

### 8.2 CLI overrides

`rag-recommend profile.json --weights my.json` loads weights before calling `recommend`.

### 8.3 Calibration (`rag-calibrate`)

**Input:** JSONL; each non-empty, non-`#` line:

```json
{"profile": { ... }, "expected_approach": "traditional"}
```

**Objective:** maximize **fraction of lines** where `recommend(profile, weights).recommended_approach` equals `expected_approach`.

**Method:** stochastic search—mutate a subset of weights and output scales, keep changes that **do not reduce** accuracy (see `calibrate.py`). Optional `--init` starts from an existing JSON.

**Important:** label accuracy is **not** retrieval quality. Use benchmarks (nDCG, answer correctness) for production validation.

---

## 9. CLI and Python API

### 9.1 Recommend

```bash
rag-recommend examples/profile_docs_kb.json
# or
python -m rag_recommender examples/profile_docs_kb.json
```

Stdin: omit the path and pipe JSON (UTF-8 text). On Windows, non-interactive runs should avoid a hanging TTY; tests use string `input` with `text=True`.

Flags: `--list-outcomes`, `--list-citations`, `--weights PATH`.

### 9.2 Library

```python
from rag_recommender import recommend, load_weights
from rag_recommender.schema import DataProfile

profile = DataProfile.model_validate({...})
result = recommend(profile)
# or
w = load_weights("weights.json")
result = recommend(profile, w)
```

`RecommendationResult` holds `recommended_approach`, `confidence`, `scores`, `outcome`, `rationale_bullets`, `citations`.

---

## 10. Worked example (mental trace)

**File:** `examples/profile_erp_sql.json` (ERP order lookup).

1. **Normalize:** unstructured 0.15, structured 0.85 (already sum to 1).
2. **Signals:** very high `requires_exact_identifiers`, `sql_like`, schema + graph, **near_realtime** updates, moderate cost pressure.
3. **Scoring:** vectorless gains large contributions from structured share, exact IDs, SQL pattern, schema/graph, cost, update penalty. Traditional is weak (little prose). Hybrid may be nonzero but typically loses to vectorless on this profile.
4. **Decision:** top pseudo-probability → **vectorless**; margin likely large → no forced hybrid.
5. **Outcome:** **O2** with citations on BM25 framework and Text-to-SQL survey.

Contrast with `profile_docs_kb.json`: high unstructured + high ambiguity + NL → **traditional**, **O1**.

---

## 11. Limitations (what to study next)

1. **No retrieval metrics:** The engine does not measure nDCG, MRR, or task accuracy. Study IR evaluation separately.
2. **Heuristic thresholds:** `0.45`, `0.55`, `0.4` update penalty in `_pick_outcome` are **policy constants**; change them only with care and tests.
3. **Single global profile:** Real systems have **per-tenant** or **per-collection** variance; you may need multiple profiles or a router upstream.
4. **Citations justify families, not products:** Papers support *why* hybrid or SQL might help—not that your chosen vector DB is optimal.

---

## 12. Suggested study exercises

1. **Derive** the normalized fractions for three invented pairs \((u,s)\) and predict which score family rises.
2. **Edit** one field at a time in `examples/profile_mixed_hybrid.json` and run the CLI; note which field flips the recommendation first.
3. **Read** `tests/test_engine.py` and map each test to a branch in §7.4.
4. **Duplicate** `examples/labeled_profiles.jsonl` with two wrong labels, run `rag-calibrate`, and read the stderr note when accuracy < 1.
5. **Sketch** a concrete hybrid architecture (router + SQL + vector) for your own workplace data.

---

## 13. Cross-references

- [README.md](../README.md) — install, quick usage, tests.
- [DECISION_POLICY.md](../DECISION_POLICY.md) — compact Mermaid diagrams.
- [RELEASING.md](../RELEASING.md) — checklist before tagging a release.
- [PYPI_SETUP.md](PYPI_SETUP.md) — PyPI trusted publishing and `PUBLISH_TO_PYPI`.
- [GITHUB_SETUP.md](GITHUB_SETUP.md) — CI, tags, branch protection.
- [CONTRIBUTING.md](../CONTRIBUTING.md) · [SECURITY.md](../SECURITY.md)
- Source modules under `src/rag_recommender/` — authoritative behavior.

---

## 14. Appendix: `ScoringWeights` field names (quick lookup)

| Prefix | Meaning |
|--------|---------|
| `trad_*` | Weights inside **traditional** raw score |
| `vect_*` | Weights inside **vectorless** raw score |
| `hyb_*` | Weights inside **hybrid** raw score |
| `score_floor`, `score_ceiling` | Clamp bounds for each raw score |
| `*_output_scale` | Multiply raw score before normalization |
| `close_margin` | Tie band → force hybrid (§7.3) |

Exact defaults are in `weights.py`; after calibration, compare your JSON against that file’s defaults to see what moved.

---

*Document version: matches project layout as of the `rag-approach-recommender` package under `src/rag_recommender/`.*
