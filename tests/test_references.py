"""Citation registry integrity."""

from rag_recommender.engine import OUTCOMES
from rag_recommender.references import CITATIONS, all_citations, cite


def test_cite_filters_unknown_keys() -> None:
    out = cite("lewis2020_rag", "does_not_exist", "gao2024_survey")
    keys = [c.key for c in out]
    assert keys == ["lewis2020_rag", "gao2024_survey"]


def test_all_citations_matches_registry_len() -> None:
    assert len(all_citations()) == len(CITATIONS)


def test_citation_fields_non_empty() -> None:
    for c in CITATIONS.values():
        assert c.key
        assert c.title
        assert c.authors
        assert c.year >= 1990
        assert c.url.startswith("http")
        assert c.takeaway


def test_outcome_keys_exist_in_citations() -> None:
    for o in OUTCOMES.values():
        for k in o.citation_keys:
            assert k in CITATIONS, f"missing citation {k} for outcome {o.id}"
