# RAG approach decision policy (one page)

This document summarizes how [`rag_recommender`](src/rag_recommender/) turns a **`DataProfile`** into **`traditional` | `vectorless` | `hybrid`**, then maps to outcome **O1–O4**. For coefficient names and defaults see [`weights.py`](src/rag_recommender/weights.py).

## Flow

```mermaid
flowchart TD
  P[DataProfile inputs] --> N[Normalize unstructured vs structured fractions]
  N --> S[compute_scores: three linear models + clamp]
  S --> O[Apply output scales from ScoringWeights]
  O --> R[Normalize to pseudo-probabilities]
  R --> T{Top1 minus runner-up less than close_margin?}
  T -->|yes, and top is not hybrid| H[Force hybrid]
  T -->|no| W[Winner = top family]
  H --> M[_pick_outcome: O1-O4 labels + citations]
  W --> M
```

## Score families (intuition)

| Branch | Boosted by | Penalized by |
|--------|------------|----------------|
| **Traditional** | Unstructured corpus, NL + ambiguous questions, multilingual/noisy text | Frequent updates, cost/latency pressure, exact-ID-on-structured |
| **Vectorless** | Structured share, exact identifiers, schema/graph, SQL/keyword queries, cost + churn | Semantic ambiguity × unstructured (soft penalty) |
| **Hybrid** | Balanced corpus mix, hybrid query pattern, exact × ambiguity interaction, schema + docs | — |

## Outcome mapping (after approach is chosen)

```mermaid
flowchart LR
  A[Approach chosen] --> T{traditional?}
  T -->|yes| C{cost or update pressure high?}
  C -->|yes| O4[O4 cost-sensitive semantic]
  C -->|no| O1[O1 dense unstructured]
  T -->|vectorless| O2[O2 structured deterministic]
  T -->|hybrid| B{mixed corpus or hybrid queries?}
  B -->|yes| O3[O3 hybrid router]
  B -->|no| D{cost pressure?}
  D -->|yes| O4
  D -->|no| O3
```

## Calibration

Labeled JSONL (`profile` + `expected_approach`) drives **stochastic hill search** over `ScoringWeights` (see [`calibrate.py`](src/rag_recommender/calibrate.py)). Use it when your domain disagrees with the default heuristic surface—not as a substitute for offline retrieval metrics.

## Citations

Outcome-level references remain in [`references.py`](src/rag_recommender/references.py); they justify **retrieval families**, not a specific vendor stack.
