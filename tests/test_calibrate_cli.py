"""Calibrate CLI entrypoint (release gate)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest


def _run_calibrate(
    repo_root: Path, env: dict[str, str], *args: str
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "rag_recommender.calibrate", *args]
    kwargs: dict[str, Any] = {
        "cwd": repo_root,
        "stdin": subprocess.DEVNULL,
        "capture_output": True,
        "text": True,
        "check": False,
        "encoding": "utf-8",
        "env": env,
        "timeout": 120,
    }
    return cast(subprocess.CompletedProcess[str], subprocess.run(cmd, **kwargs))


def test_calibrate_cli_with_init_weights(
    repo_root: Path, subprocess_env: dict[str, str], tmp_path: Path
) -> None:
    labeled = repo_root / "examples" / "labeled_profiles.jsonl"
    init_path = tmp_path / "init.json"
    init_path.write_text(
        json.dumps({"close_margin": 0.09, "traditional_output_scale": 1.01}),
        encoding="utf-8",
    )
    out = tmp_path / "out.json"
    proc = _run_calibrate(
        repo_root,
        subprocess_env,
        str(labeled),
        "--init",
        str(init_path),
        "-o",
        str(out),
        "--trials",
        "5",
        "--seed",
        "2",
    )
    assert proc.returncode == 0, proc.stderr
    assert out.is_file()


def test_calibrate_cli_writes_weights(
    repo_root: Path, subprocess_env: dict[str, str], tmp_path: Path
) -> None:
    labeled = repo_root / "examples" / "labeled_profiles.jsonl"
    out = tmp_path / "out.json"
    proc = _run_calibrate(
        repo_root,
        subprocess_env,
        str(labeled),
        "-o",
        str(out),
        "--trials",
        "30",
        "--seed",
        "7",
    )
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["n_examples"] == 6
    assert report["accuracy"] == 1.0
    assert out.is_file()
    weights = json.loads(out.read_text(encoding="utf-8"))
    assert "close_margin" in weights


def test_calibrate_cli_notes_low_accuracy_on_stderr(
    repo_root: Path, subprocess_env: dict[str, str], tmp_path: Path
) -> None:
    bad = tmp_path / "bad.jsonl"
    bad.write_text(
        '{"profile": {"name": "x", "unstructured_text_fraction": 0.92, '
        '"structured_or_tabular_fraction": 0.08, "requires_exact_identifiers": 0.2, '
        '"semantic_query_ambiguity": 0.78, "cost_or_latency_pressure": 0.25, '
        '"dominant_query_pattern": "natural_language"}, '
        '"expected_approach": "vectorless"}\n',
        encoding="utf-8",
    )
    out = tmp_path / "w.json"
    proc = _run_calibrate(
        repo_root,
        subprocess_env,
        str(bad),
        "-o",
        str(out),
        "--trials",
        "0",
        "--seed",
        "1",
    )
    assert proc.returncode == 0, proc.stderr
    assert "accuracy" in proc.stdout
    assert "Note:" in proc.stderr or "accuracy" in proc.stderr.lower()
