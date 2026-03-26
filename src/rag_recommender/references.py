"""
Curated citations supporting retrieval design choices.
Keys are stable IDs attached to recommendation rationales.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Citation:
    key: str
    title: str
    authors: str
    year: int
    venue_or_type: str
    url: str
    takeaway: str


CITATIONS: dict[str, Citation] = {
    "lewis2020_rag": Citation(
        key="lewis2020_rag",
        title="Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        authors="Lewis, Perez, et al.",
        year=2020,
        venue_or_type="NeurIPS",
        url="https://arxiv.org/abs/2005.11401",
        takeaway="Established dense retrieval + LM generation as a general recipe for "
        "knowledge-intensive tasks; motivates vector (or dense) retrieval when grounding "
        "in large unstructured corpora.",
    ),
    "gao2024_survey": Citation(
        key="gao2024_survey",
        title="Retrieval-Augmented Generation for Large Language Models: A Survey",
        authors="Gao, Xiong, et al.",
        year=2024,
        venue_or_type="arXiv survey",
        url="https://arxiv.org/abs/2312.10997",
        takeaway="Surveys modular RAG; hybrid and multi-source retrieval are recurring "
        "themes when corpora mix modalities or precision requirements differ by query.",
    ),
    "robertson2009_bm25": Citation(
        key="robertson2009_bm25",
        title="The Probabilistic Relevance Framework: BM25 and Beyond",
        authors="Robertson & Zaragoza",
        year=2009,
        venue_or_type="Foundations and Trends in IR",
        url="https://dl.acm.org/doi/10.1561/1500000019",
        takeaway="Lexical scoring (BM25-style) remains strong for exact term overlap and "
        "keyword-heavy queries without embedding cost — core to vectorless baselines.",
    ),
    "khattab2020_colbert": Citation(
        key="khattab2020_colbert",
        title="ColBERT: Efficient and Effective Passage Search via Contextualized "
        "Late Interaction over BERT",
        authors="Khattab & Zaharia",
        year=2020,
        venue_or_type="SIGIR",
        url="https://arxiv.org/abs/2004.12832",
        takeaway="Shows neural dense/late-interaction retrieval improves semantic matching "
        "beyond pure lexical search — supports traditional / dense vector pipelines.",
    ),
    "singh2026_vectorless_practitioner": Citation(
        key="singh2026_vectorless_practitioner",
        title="Traditional vs vectorless RAG and hybrid retrieval (practitioner framing)",
        authors="Singh, S.",
        year=2026,
        venue_or_type="LinkedIn post",
        url="https://www.linkedin.com/posts/sarbjithanjra_futuristic-ai-rag-share-7442033209401339904-yNmp",
        takeaway="Contrasts embedding+vector DB overhead with keyword/SQL/graph-style "
        "deterministic retrieval; argues hybrid often wins in production.",
    ),
    "liu2025_text2sql_survey": Citation(
        key="liu2025_text2sql_survey",
        title="A Survey of Text-to-SQL in the Era of LLMs: Where are we, and where are we going?",
        authors="Liu, X., Shen, S., Li, B., et al.",
        year=2025,
        venue_or_type="IEEE TKDE (arXiv:2408.05109)",
        url="https://arxiv.org/abs/2408.05109",
        takeaway="Maps NL-to-SQL lifecycle (schema linking, ambiguity, evaluation); "
        "supports treating SQL/structured retrieval as primary when answers are "
        "database-grounded — core vectorless or hybrid path for tabular backends.",
    ),
}


def cite(*keys: str) -> list[Citation]:
    out: list[Citation] = []
    for k in keys:
        if k in CITATIONS:
            out.append(CITATIONS[k])
    return out


def all_citations() -> list[Citation]:
    return list(CITATIONS.values())
