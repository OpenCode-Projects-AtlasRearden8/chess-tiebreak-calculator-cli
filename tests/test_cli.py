from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str):
    return subprocess.run(
        [sys.executable, "-m", "chess_tiebreak", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_prints_markdown_by_default() -> None:
    result = run_cli("examples/club-night.pgn")
    assert result.returncode == 0
    assert "# Tournament standings" in result.stdout
    assert "| 1 | Avery | 2.5 |" in result.stdout
    assert result.stderr == ""


def test_json_output_and_explicit_csv_format() -> None:
    result = run_cli(
        "examples/club-night.csv", "--input-format", "csv", "--format", "json"
    )
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["game_count"] == 12
    assert payload["standings"][0]["player"] == "Avery"


def test_writes_output_file(tmp_path) -> None:
    destination = tmp_path / "standings.md"
    result = run_cli(
        "examples/club-night.pgn",
        "--sort",
        "sonneborn-berger,buchholz",
        "--output",
        str(destination),
    )
    assert result.returncode == 0
    assert result.stdout == ""
    text = destination.read_text(encoding="utf-8")
    assert "Sorted by: Sonneborn-Berger, Buchholz" in text


def test_reports_missing_file_cleanly() -> None:
    result = run_cli("does-not-exist.pgn")
    assert result.returncode == 2
    assert "chess-tiebreak: error:" in result.stderr
    assert "does-not-exist.pgn" in result.stderr


def test_reports_bad_sort_cleanly() -> None:
    result = run_cli("examples/club-night.pgn", "--sort", "coin-flip")
    assert result.returncode == 2
    assert "Unknown tiebreak" in result.stderr


def test_version() -> None:
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.startswith("chess-tiebreak ")
