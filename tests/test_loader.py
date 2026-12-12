from __future__ import annotations

import pytest

from chess_tiebreak.errors import ChessTiebreakError
from chess_tiebreak.loader import load_games


def test_auto_detects_pgn_with_unknown_extension(tmp_path) -> None:
    source = tmp_path / "results"
    source.write_text(
        '[White "Alice"]\n[Black "Bob"]\n[Result "1-0"]\n\n1-0\n',
        encoding="utf-8",
    )
    games = load_games(source)
    assert games[0].result_code == "1-0"


def test_explicit_format_overrides_csv_extension(tmp_path) -> None:
    source = tmp_path / "results.csv"
    source.write_text(
        '[White "Alice"]\n[Black "Bob"]\n[Result "0-1"]\n\n0-1\n',
        encoding="utf-8",
    )
    games = load_games(source, input_format="pgn")
    assert games[0].result_code == "0-1"


def test_empty_file_gets_a_clear_error(tmp_path) -> None:
    source = tmp_path / "empty.csv"
    source.write_text("", encoding="utf-8")
    with pytest.raises(ChessTiebreakError, match="empty"):
        load_games(source)
