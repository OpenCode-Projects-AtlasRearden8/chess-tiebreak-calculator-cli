from __future__ import annotations

from pathlib import Path

import pytest

from chess_tiebreak.csv_results import parse_csv
from chess_tiebreak.errors import ChessTiebreakError

ROOT = Path(__file__).resolve().parents[1]


def test_parses_sample_csv_and_optional_round() -> None:
    games = parse_csv((ROOT / "examples" / "club-night.csv").read_text(encoding="utf-8"))
    assert len(games) == 12
    assert games[0].round == 1
    assert games[-1].round == 4
    assert games[0].result_code == "1-0"


def test_headers_are_case_insensitive_and_accept_bom() -> None:
    text = "\ufeff White , Black , RESULT \nAlice,Bob,draw\n"
    games = parse_csv(text)
    assert games[0].result_code == "1/2-1/2"


def test_accepts_friendly_results_and_bye() -> None:
    text = (
        "white,black,result,round\n"
        "Alice,Bob,white,1\n"
        "Carol,Dana,black,1\n"
        "Eli,,bye,2\n"
        ",,,\n"
    )
    games = parse_csv(text)
    assert [game.result_code for game in games] == ["1-0", "0-1", "bye"]
    assert games[2].is_bye
    assert games[2].round == 2


def test_skips_blank_rows() -> None:
    text = "white,black,result\nAlice,Bob,1-0\n,,,\n"
    assert len(parse_csv(text)) == 1


def test_rejects_missing_required_headers() -> None:
    with pytest.raises(ChessTiebreakError, match="Missing: result"):
        parse_csv("white,black\nAlice,Bob\n")


def test_rejects_unknown_result() -> None:
    with pytest.raises(ChessTiebreakError, match="Unsupported result"):
        parse_csv("white,black,result\nAlice,Bob,2-0\n")


def test_rejects_self_play() -> None:
    with pytest.raises(ChessTiebreakError, match="cannot play themselves"):
        parse_csv("white,black,result\nAlice,Alice,1-0\n")


def test_rejects_bad_bye_row() -> None:
    with pytest.raises(ChessTiebreakError, match="must leave black empty"):
        parse_csv("white,black,result\nAlice,Bob,bye\n")


def test_rejects_invalid_round() -> None:
    with pytest.raises(ChessTiebreakError, match="round must be a whole number"):
        parse_csv("round,white,black,result\none,Alice,Bob,1-0\n")


def test_rejects_empty_csv() -> None:
    with pytest.raises(ChessTiebreakError, match="empty"):
        parse_csv("\n")
