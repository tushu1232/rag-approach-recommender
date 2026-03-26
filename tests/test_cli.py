"""CLI smoke tests via subprocess (release gate)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest


def _run(
    repo_root: Path,
    env: dict[str, str],
    *args: str,
    stdin_text: str | None = None,
    timeout: int = 60,
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", *args]
    kwargs: dict[str, Any] = {
        "cwd": repo_root,
        "capture_output": True,
        "text": True,
        "check": False,
        "encoding": "utf-8",
        "env": env,
        "timeout": timeout,
    }
    if stdin_text is None:
        kwargs["stdin"] = subprocess.DEVNULL
    else:
        kwargs["input"] = stdin_text
    return cast(subprocess.CompletedProcess[str], subprocess.run(cmd, **kwargs))


def test_cli_recommend_example(repo_root: Path, subprocess_env: dict[str, str]) -> None:
    ex = repo_root / "examples" / "profile_docs_kb.json"
    proc = _run(repo_root, subprocess_env, "rag_recommender", str(ex))
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["recommended_approach"] == "traditional"
    assert data["outcome"]["id"] == "O1_dense_unstructured"


def test_cli_list_outcomes(repo_root: Path, subprocess_env: dict[str, str]) -> None:
    proc = _run(repo_root, subprocess_env, "rag_recommender", "--list-outcomes")
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert "O1_dense_unstructured" in data


def test_cli_list_citations(repo_root: Path, subprocess_env: dict[str, str]) -> None:
    proc = _run(repo_root, subprocess_env, "rag_recommender", "--list-citations")
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    keys = {c["key"] for c in data}
    assert "lewis2020_rag" in keys


def test_cli_stdin_profile(repo_root: Path, subprocess_env: dict[str, str]) -> None:
    raw = (repo_root / "examples" / "profile_erp_sql.json").read_text(encoding="utf-8")
    proc = _run(repo_root, subprocess_env, "rag_recommender", stdin_text=raw)
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["recommended_approach"] == "vectorless"


def test_cli_weights_override(
    repo_root: Path, subprocess_env: dict[str, str], tmp_path: Path
) -> None:
    weights = {
        "trad_unstructured": 0.01,
        "trad_ambiguity": 0.01,
        "vect_structured": 9.0,
        "vect_exact_ids": 9.0,
        "hyb_corpus_mix": 0.01,
        "hyb_hybrid_pattern": 0.01,
        "hyb_exact_ambiguity": 0.01,
        "hyb_schema_unstructured": 0.01,
        "hyb_graph": 0.01,
        "traditional_output_scale": 1.0,
        "vectorless_output_scale": 1.0,
        "hybrid_output_scale": 1.0,
        "close_margin": 0.02,
        "trad_multilingual": 0.5,
        "trad_natural_language": 0.4,
        "trad_hybrid_pattern": 0.2,
        "trad_update_penalty": 0.6,
        "trad_cost_pressure": 0.35,
        "trad_exact_struct": 0.25,
        "vect_schema": 0.5,
        "vect_graph": 0.45,
        "vect_sql_pattern": 0.5,
        "vect_keyword_pattern": 0.35,
        "vect_cost_pressure": 0.55,
        "vect_update_penalty": 0.45,
        "vect_semantic_unstruct_penalty": 0.5,
        "score_floor": 0.05,
        "score_ceiling": 3.5,
    }
    wpath = tmp_path / "w.json"
    wpath.write_text(json.dumps(weights), encoding="utf-8")
    prof = repo_root / "examples" / "profile_docs_kb.json"
    proc = _run(
        repo_root,
        subprocess_env,
        "rag_recommender",
        str(prof),
        "--weights",
        str(wpath),
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["recommended_approach"] == "vectorless"
