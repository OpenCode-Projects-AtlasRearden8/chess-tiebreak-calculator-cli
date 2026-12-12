from __future__ import annotations

from pathlib import Path

import pytest

from chess_tiebreak.errors import ChessTiebreakError
from chess_tiebreak.pgn import parse_pgn

ROOT = Path(__file__).resolve().parents[1]


def test_parses_standard_multi_game_pgn() -> None:
    games = parse_pgn((ROOT / "examples" / "club-night.pgn").read_text(encoding="utf-8"))
    assert len(games) == 12
    assert games[0].white == "Avery"
    assert games[0].black == "Blake"
    assert games[0].result_code == "1-0"
    assert games[6].result_code == "1/2-1/2"


def test_parses_escaped_quotes_and_black_win() -> None:
    text = """
[White "A \\"Ace\\" Adams"]
[Black "Bea Brown"]
[Result "0-1"]

1. e4 e5 0-1
"""
    games = parse_pgn(text)
    assert games[0].white == 'A "Ace" Adams'
    assert games[0].black == "Bea Brown"
    assert games[0].result_code == "0-1"


def test_parses_bye_on_either_side() -> None:
    text = """
[White "Alice"]
[Black "BYE"]
[Result "1-0"]

1-0

[White "BYE"]
[Black "Bob"]
[Result "0-1"]

0-1
"""
    games = parse_pgn(text)
    assert games[0].is_bye
    assert games[0].white == "Alice"
    assert games[1].is_bye
    assert games[1].white == "Bob"


def test_rejects_missing_result() -> None:
    text = """
[White "Alice"]
[Black "Bob"]

1. e4 e5
"""
    with pytest.raises(ChessTiebreakError, match="Result tag"):
        parse_pgn(text)


def test_rejects_unfinished_game() -> None:
    text = """
[White "Alice"]
[Black "Bob"]
[Result "*"]

1. e4 e5 *
"""
    with pytest.raises(ChessTiebreakError, match="Unsupported result"):
        parse_pgn(text)


def test_rejects_duplicate_tag() -> None:
    text = """
[White "Alice"]
[White "Bob"]
[Black "Carol"]
[Result "1-0"]

1-0
"""
    with pytest.raises(ChessTiebreakError, match="duplicate White"):
        parse_pgn(text)


def test_rejects_ambiguous_bye_result_without_bye_player() -> None:
    text = """
[White "Alice"]
[Black "Bob"]
[Result "bye"]

bye
"""
    with pytest.raises(ChessTiebreakError, match='mark a bye with Black "BYE"'):
        parse_pgn(text)


def test_rejects_empty_input() -> None:
    with pytest.raises(ChessTiebreakError, match="empty"):
        parse_pgn("   \n")
