"""Pytest fixtures and shared paths."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from rag_recommender.schema import DataProfile, QueryPattern, UpdateCadence


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def examples_dir(repo_root: Path) -> Path:
    return repo_root / "examples"


@pytest.fixture
def subprocess_env(repo_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo_root / "src")
    return env


@pytest.fixture
def profile_docs_kb(examples_dir: Path) -> DataProfile:
    data = json.loads((examples_dir / "profile_docs_kb.json").read_text(encoding="utf-8"))
    return DataProfile.model_validate(data)


@pytest.fixture
def profile_erp_sql(examples_dir: Path) -> DataProfile:
    data = json.loads((examples_dir / "profile_erp_sql.json").read_text(encoding="utf-8"))
    return DataProfile.model_validate(data)


@pytest.fixture
def profile_mixed_hybrid(examples_dir: Path) -> DataProfile:
    data = json.loads((examples_dir / "profile_mixed_hybrid.json").read_text(encoding="utf-8"))
    return DataProfile.model_validate(data)


@pytest.fixture
def minimal_profile() -> DataProfile:
    return DataProfile(
        name="minimal",
        unstructured_text_fraction=0.5,
        structured_or_tabular_fraction=0.5,
        requires_exact_identifiers=0.0,
        semantic_query_ambiguity=0.0,
        cost_or_latency_pressure=0.0,
        update_cadence=UpdateCadence.STATIC,
        dominant_query_pattern=QueryPattern.KEYWORD,
        has_declarative_schema=False,
        has_graph_or_relational_links=False,
        multilingual_or_noisy_text=False,
    )
