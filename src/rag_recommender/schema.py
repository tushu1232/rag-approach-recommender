"""Input profile for RAG pipeline characterization."""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class UpdateCadence(str, Enum):
    STATIC = "static"
    PERIODIC = "periodic"
    FREQUENT = "frequent"
    NEAR_REALTIME = "near_realtime"


class QueryPattern(str, Enum):
    KEYWORD = "keyword"
    NATURAL_LANGUAGE = "natural_language"
    SQL_LIKE = "sql_like"
    HYBRID_QUERIES = "hybrid_queries"


class DataProfile(BaseModel):
    """
    Observable characteristics of the knowledge base and query stream.
    All scores are 0.0–1.0 unless noted.
    """

    name: str = Field(default="unnamed_profile", description="Label for reports.")

    unstructured_text_fraction: float = Field(
        ge=0.0,
        le=1.0,
        description="Share of corpus that is prose/PDFs/HTML vs structured rows.",
    )
    structured_or_tabular_fraction: float = Field(
        ge=0.0,
        le=1.0,
        description="Tables, CRM rows, metrics, SKUs — SQL/graph friendly.",
    )
    requires_exact_identifiers: float = Field(
        ge=0.0,
        le=1.0,
        description="Need policy IDs, legal clauses, SKU, version numbers, not paraphrases.",
    )
    semantic_query_ambiguity: float = Field(
        ge=0.0,
        le=1.0,
        description="Users ask vague/conceptual questions vs precise lookups.",
    )
    cost_or_latency_pressure: float = Field(
        ge=0.0,
        le=1.0,
        description="Embedding/index cost and tail latency are sensitive.",
    )
    update_cadence: UpdateCadence = Field(
        default=UpdateCadence.PERIODIC,
        description="How often source data changes (re-embedding burden).",
    )
    dominant_query_pattern: QueryPattern = Field(
        default=QueryPattern.NATURAL_LANGUAGE,
    )
    has_declarative_schema: bool = Field(
        default=False,
        description="SQL schema, ontology, or graph schema available for deterministic retrieval.",
    )
    has_graph_or_relational_links: bool = Field(
        default=False,
        description="Explicit foreign keys, knowledge graph, or navigable relations.",
    )
    multilingual_or_noisy_text: bool = Field(
        default=False,
        description="Cross-language or OCR/noisy text where fuzzy matching helps.",
    )

    model_config = {"extra": "forbid"}

    def normalized(self) -> "DataProfile":
        """Ensure structured + unstructured fractions are coherent for scoring."""
        u = self.unstructured_text_fraction
        s = self.structured_or_tabular_fraction
        total = u + s
        if total <= 0:
            u, s = 0.5, 0.5
        else:
            u, s = u / total, s / total
        return self.model_copy(
            update={"unstructured_text_fraction": u, "structured_or_tabular_fraction": s}
        )


ApproachName = Literal["traditional", "vectorless", "hybrid"]
