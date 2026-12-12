from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .errors import ChessTiebreakError
from .models import Game, PlayerStanding, TournamentReport


@dataclass(frozen=True)
class TiebreakInfo:
    key: str
    label: str
    abbreviation: str
    description: str


TIEBREAKS: dict[str, TiebreakInfo] = {
    "buchholz": TiebreakInfo(
        key="buchholz",
        label="Buchholz",
        abbreviation="BH",
        description=(
            "Adds up the final scores of every opponent. A higher total means "
            "a tougher schedule; byes add no opponent."
        ),
    ),
    "median-buchholz": TiebreakInfo(
        key="median-buchholz",
        label="Median Buchholz",
        abbreviation="MBH",
        description=(
            "Buchholz with the strongest and weakest opponent scores removed, "
            "which limits the effect of one unusually hard or easy game. With "
            "fewer than three opponents, all opponent scores are used."
        ),
    ),
    "sonneborn-berger": TiebreakInfo(
        key="sonneborn-berger",
        label="Sonneborn-Berger",
        abbreviation="SB",
        description=(
            "Adds each opponent's final score multiplied by the points you "
            "scored against them. Beating strong opponents counts more; byes "
            "add nothing."
        ),
    ),
    "head-to-head": TiebreakInfo(
        key="head-to-head",
        label="Head-to-head",
        abbreviation="H2H",
        description=(
            "Adds the game points you scored only against players who finished "
            "on the same score. It measures direct encounters inside a tied "
            "group; byes add nothing."
        ),
    ),
}

DEFAULT_SORT = tuple(TIEBREAKS)

_ALIASES = {
    "buchholz": "buchholz",
    "bh": "buchholz",
    "median": "median-buchholz",
    "median-buchholz": "median-buchholz",
    "mbh": "median-buchholz",
    "sonneborn": "sonneborn-berger",
    "sonneborn-berger": "sonneborn-berger",
    "sb": "sonneborn-berger",
    "head-to-head": "head-to-head",
    "headtohead": "head-to-head",
    "h2h": "head-to-head",
}


def normalize_sort_order(value: Iterable[str] | str | None) -> tuple[str, ...]:
    if value is None:
        return DEFAULT_SORT
    if isinstance(value, str):
        parts = value.split(",")
    else:
        parts = list(value)

    normalized: list[str] = []
    for part in parts:
        token = part.strip().casefold().replace("_", "-").replace(" ", "-")
        while "--" in token:
            token = token.replace("--", "-")
        if not token:
            continue
        if token not in _ALIASES:
            valid = ", ".join(TIEBREAKS)
            raise ChessTiebreakError(
                f"Unknown tiebreak {part.strip()!r}. Choose from: {valid}."
            )
        key = _ALIASES[token]
        if key in normalized:
            raise ChessTiebreakError(
                f"Tiebreak {TIEBREAKS[key].label!r} was selected more than once."
            )
        normalized.append(key)

    if not normalized:
        raise ChessTiebreakError("Choose at least one tiebreak to sort by.")
    return tuple(normalized)


def _validate_game(game: Game, number: int) -> None:
    if not game.white.strip():
        raise ChessTiebreakError(f"Game {number} has an empty White name.")
    if game.black is not None:
        if not game.black.strip():
            raise ChessTiebreakError(f"Game {number} has an empty Black name.")
        if game.black == game.white:
            raise ChessTiebreakError(f"Game {number} has the same player on both sides.")


def compute_standings(
    games: list[Game],
    sort_order: Iterable[str] | str | None = None,
    source: str | None = None,
) -> TournamentReport:
    if not games:
        raise ChessTiebreakError("At least one game is required.")

    order = normalize_sort_order(sort_order)
    scores: dict[str, float] = {}
    opponents: dict[str, list[str]] = {}
    game_results: dict[str, list[tuple[str, float]]] = {}
    games_played: dict[str, int] = {}
    byes: dict[str, int] = {}

    def add_player(name: str) -> None:
        if name not in scores:
            scores[name] = 0.0
            opponents[name] = []
            game_results[name] = []
            games_played[name] = 0
            byes[name] = 0

    for number, game in enumerate(games, start=1):
        _validate_game(game, number)
        add_player(game.white)
        scores[game.white] += game.white_points

        if game.black is None:
            byes[game.white] += 1
            continue

        add_player(game.black)
        scores[game.black] += game.black_points
        games_played[game.white] += 1
        games_played[game.black] += 1
        opponents[game.white].append(game.black)
        opponents[game.black].append(game.white)
        game_results[game.white].append((game.black, game.white_points))
        game_results[game.black].append((game.white, game.black_points))

    buchholz: dict[str, float] = {}
    median_buchholz: dict[str, float] = {}
    sonneborn_berger: dict[str, float] = {}

    for name in scores:
        opponent_scores = sorted(scores[opponent] for opponent in opponents[name])
        buchholz[name] = sum(opponent_scores)
        if len(opponent_scores) >= 3:
            median_buchholz[name] = sum(opponent_scores[1:-1])
        else:
            median_buchholz[name] = sum(opponent_scores)
        sonneborn_berger[name] = sum(
            scores[opponent] * points for opponent, points in game_results[name]
        )

    score_groups: dict[float, list[str]] = {}
    for name, score in scores.items():
        score_groups.setdefault(round(score, 6), []).append(name)

    head_to_head: dict[str, float] = {name: 0.0 for name in scores}
    for name, results in game_results.items():
        group = score_groups[round(scores[name], 6)]
        tied_opponents = set(group) - {name}
        head_to_head[name] = sum(
            points for opponent, points in results if opponent in tied_opponents
        )

    values = {
        "buchholz": buchholz,
        "median-buchholz": median_buchholz,
        "sonneborn-berger": sonneborn_berger,
        "head-to-head": head_to_head,
    }

    rows = []
    for name, score in scores.items():
        comparison = tuple([-score] + [-values[key][name] for key in order])
        rows.append((comparison, name))

    rows.sort(key=lambda item: (item[0], item[1].casefold(), item[1]))

    standings: list[PlayerStanding] = []
    previous: tuple[float, ...] | None = None
    current_rank = 0
    for index, (comparison, name) in enumerate(rows, start=1):
        if comparison != previous:
            current_rank = index
            previous = comparison
        standings.append(
            PlayerStanding(
                rank=current_rank,
                name=name,
                score=scores[name],
                buchholz=buchholz[name],
                median_buchholz=median_buchholz[name],
                sonneborn_berger=sonneborn_berger[name],
                head_to_head=head_to_head[name],
                games_played=games_played[name],
                byes=byes[name],
            )
        )

    return TournamentReport(
        players=standings,
        game_count=len(games),
        sort_order=order,
        source=source,
    )
