from __future__ import annotations

import re

from .errors import ChessTiebreakError
from .models import Game
from .normalize import clean_name, normalize_result, points_for_result

_TAG_RE = re.compile(r'^\[([A-Za-z0-9_]+)\s+"((?:[^"\\]|\\.)*)"\]\s*$')
_ESCAPE_RE = re.compile(r'\\(["\\])')


def _unescape_tag(value: str) -> str:
    return _ESCAPE_RE.sub(r"\1", value)


def _finish_game(
    tags: dict[str, str], moves: list[str], game_number: int
) -> Game | None:
    if not tags and not moves:
        return None
    if not tags:
        raise ChessTiebreakError(
            f"PGN game {game_number} has moves but no tag section."
        )

    white = clean_name(tags.get("White", ""))
    black = clean_name(tags.get("Black", ""))
    result_raw = tags.get("Result", "").strip()

    if not white or not black:
        raise ChessTiebreakError(
            f"PGN game {game_number} needs both White and Black tags."
        )
    if not result_raw:
        raise ChessTiebreakError(
            f"PGN game {game_number} needs a Result tag such as 1-0."
        )

    result = normalize_result(result_raw)
    white_is_bye = white.upper() == "BYE"
    black_is_bye = black.upper() == "BYE"

    if white_is_bye and black_is_bye:
        raise ChessTiebreakError(
            f"PGN game {game_number} cannot have BYE on both sides."
        )
    if white_is_bye or black_is_bye:
        player = black if white_is_bye else white
        return Game(player, None, 1.0, 0.0)
    if result == "bye":
        raise ChessTiebreakError(
            f"PGN game {game_number}: mark a bye with Black \"BYE\" (or White "
            "\"BYE\") and a normal result such as 1-0."
        )

    white_points, black_points = points_for_result(result)
    return Game(white, black, white_points, black_points)


def parse_pgn(text: str) -> list[Game]:
    """Parse completed games from PGN text using only the tag section."""
    if not text.strip():
        raise ChessTiebreakError("The PGN input is empty.")

    games: list[Game] = []
    tags: dict[str, str] = {}
    moves: list[str] = []
    seen_moves = False
    game_number = 1

    def finish() -> None:
        nonlocal tags, moves, seen_moves, game_number
        game = _finish_game(tags, moves, game_number)
        if game is not None:
            games.append(game)
            game_number += 1
        tags = {}
        moves = []
        seen_moves = False

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip().lstrip("\ufeff")
        if not line:
            continue

        tag_match = _TAG_RE.match(line)
        if tag_match:
            if seen_moves:
                finish()
            key, value = tag_match.groups()
            if key in tags:
                raise ChessTiebreakError(
                    f"PGN line {line_number}: duplicate {key} tag."
                )
            tags[key] = _unescape_tag(value)
            continue

        if line.startswith("["):
            raise ChessTiebreakError(
                f"PGN line {line_number}: malformed tag line. "
                "Expected [Tag \"value\"]."
            )

        seen_moves = True
        moves.append(line)

    finish()

    if not games:
        raise ChessTiebreakError("No completed games were found in the PGN input.")
    return games
