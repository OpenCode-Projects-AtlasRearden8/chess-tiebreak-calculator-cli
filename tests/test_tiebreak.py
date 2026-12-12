from __future__ import annotations

from pathlib import Path

import pytest

from chess_tiebreak.errors import ChessTiebreakError
from chess_tiebreak.loader import load_games
from chess_tiebreak.models import Game
from chess_tiebreak.tiebreak import (
    compute_standings,
    normalize_sort_order,
)

ROOT = Path(__file__).resolve().parents[1]


def sample_report(sort_order=None):
    games = load_games(ROOT / "examples" / "club-night.pgn")
    return compute_standings(games, sort_order=sort_order, source="club-night.pgn")


def test_sample_scores_and_all_tiebreaks() -> None:
    report = sample_report()
    by_name = {player.name: player for player in report.players}

    assert by_name["Avery"].score == 2.5
    assert by_name["Avery"].buchholz == 9.0
    assert by_name["Avery"].median_buchholz == 4.5
    assert by_name["Avery"].sonneborn_berger == 6.0
    assert by_name["Avery"].head_to_head == 2.0

    assert by_name["Blake"].buchholz == 7.0
    assert by_name["Blake"].median_buchholz == 4.0
    assert by_name["Blake"].sonneborn_berger == 3.5
    assert by_name["Blake"].head_to_head == 0.0

    assert by_name["Casey"].sonneborn_berger == 4.25
    assert by_name["Devon"].sonneborn_berger == 3.0
    assert by_name["Emery"].sonneborn_berger == 3.0
    assert by_name["Finley"].sonneborn_berger == 1.25


def test_sample_ranking_uses_selected_tiebreaks_and_shares_exact_ties() -> None:
    report = sample_report()
    assert [player.name for player in report.players] == [
        "Avery",
        "Casey",
        "Blake",
        "Devon",
        "Emery",
        "Finley",
    ]
    assert [player.rank for player in report.players] == [1, 2, 3, 4, 4, 6]
    assert report.sort_order == (
        "buchholz",
        "median-buchholz",
        "sonneborn-berger",
        "head-to-head",
    )


def test_head_to_head_only_counts_players_on_the_same_score() -> None:
    games = [
        Game("Alice", "Bob", 1.0, 0.0),
        Game("Carol", "Dana", 1.0, 0.0),
        Game("Alice", "Carol", 1.0, 0.0),
        Game("Bob", "Dana", 1.0, 0.0),
        Game("Dana", "Alice", 1.0, 0.0),
        Game("Bob", "Carol", 1.0, 0.0),
    ]
    report = compute_standings(games)
    by_name = {player.name: player for player in report.players}
    assert by_name["Alice"].score == 2.0
    assert by_name["Bob"].score == 2.0
    assert by_name["Alice"].head_to_head == 1.0
    assert by_name["Bob"].head_to_head == 0.0
    assert by_name["Carol"].head_to_head == 1.0
    assert by_name["Dana"].head_to_head == 0.0


def test_byes_award_a_point_but_have_no_opponent() -> None:
    games = [
        Game("Alice", None, 1.0, 0.0),
        Game("Bob", None, 1.0, 0.0),
        Game("Alice", "Bob", 1.0, 0.0),
    ]
    report = compute_standings(games)
    by_name = {player.name: player for player in report.players}

    assert by_name["Alice"].score == 2.0
    assert by_name["Alice"].buchholz == 1.0
    assert by_name["Alice"].median_buchholz == 1.0
    assert by_name["Alice"].sonneborn_berger == 1.0
    assert by_name["Alice"].byes == 1
    assert by_name["Alice"].games_played == 1

    assert by_name["Bob"].score == 1.0
    assert by_name["Bob"].buchholz == 2.0
    assert by_name["Bob"].byes == 1


def test_median_uses_all_scores_with_fewer_than_three_opponents() -> None:
    games = [
        Game("Alice", "Bob", 1.0, 0.0),
        Game("Alice", "Carol", 0.5, 0.5),
        Game("Bob", "Carol", 1.0, 0.0),
    ]
    report = compute_standings(games)
    alice = next(player for player in report.players if player.name == "Alice")
    assert alice.buchholz == 1.5
    assert alice.median_buchholz == 1.5


def test_sort_aliases_and_order() -> None:
    assert normalize_sort_order("bh, h2h") == ("buchholz", "head-to-head")
    assert normalize_sort_order("median buchholz,sb") == (
        "median-buchholz",
        "sonneborn-berger",
    )
    with pytest.raises(ChessTiebreakError, match="selected more than once"):
        normalize_sort_order("buchholz,bh")
    with pytest.raises(ChessTiebreakError, match="Unknown tiebreak"):
        normalize_sort_order("vibes")


def test_no_games_is_an_error() -> None:
    with pytest.raises(ChessTiebreakError, match="At least one game"):
        compute_standings([])
