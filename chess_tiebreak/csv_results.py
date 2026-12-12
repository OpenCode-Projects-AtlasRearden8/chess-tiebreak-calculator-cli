from __future__ import annotations

import csv
import io

from .errors import ChessTiebreakError
from .models import Game
from .normalize import clean_name, normalize_result, points_for_result


def _parse_round(raw: str, line_number: int) -> int | None:
    value = raw.strip()
    if not value:
        return None
    try:
        number = int(value)
    except ValueError as exc:
        raise ChessTiebreakError(
            f"CSV row {line_number}: round must be a whole number, got {raw!r}."
        ) from exc
    if number < 1:
        raise ChessTiebreakError(
            f"CSV row {line_number}: round must be at least 1."
        )
    return number


def parse_csv(text: str) -> list[Game]:
    """Parse a results CSV with white, black, and result columns."""
    if not text.strip():
        raise ChessTiebreakError("The CSV input is empty.")

    stream = io.StringIO(text.lstrip("\ufeff"))
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        raise ChessTiebreakError("The CSV input has no header row.")

    column_for: dict[str, str] = {}
    for original in reader.fieldnames:
        key = original.strip().casefold()
        if not key:
            continue
        if key in column_for:
            raise ChessTiebreakError(f"CSV header {original!r} appears more than once.")
        column_for[key] = original

    missing = [name for name in ("white", "black", "result") if name not in column_for]
    if missing:
        raise ChessTiebreakError(
            "CSV header must include white, black, and result. "
            f"Missing: {', '.join(missing)}."
        )

    games: list[Game] = []
    for line_number, row in enumerate(reader, start=2):
        white_raw = (row.get(column_for["white"]) or "").strip()
        black_raw = (row.get(column_for["black"]) or "").strip()
        result_raw = (row.get(column_for["result"]) or "").strip()
        round_raw = (
            (row.get(column_for["round"]) or "").strip()
            if "round" in column_for
            else ""
        )

        if not any((white_raw, black_raw, result_raw, round_raw)):
            continue
        if not result_raw:
            raise ChessTiebreakError(f"CSV row {line_number}: result is required.")

        result = normalize_result(result_raw)
        round_number = _parse_round(round_raw, line_number)
        white = clean_name(white_raw)
        black = clean_name(black_raw)

        if result == "bye":
            if not white:
                raise ChessTiebreakError(
                    f"CSV row {line_number}: put the player receiving the bye "
                    "in the white column."
                )
            if black and black.upper() != "BYE":
                raise ChessTiebreakError(
                    f"CSV row {line_number}: a bye row must leave black empty "
                    "or use BYE."
                )
            games.append(Game(white, None, 1.0, 0.0, round_number))
            continue

        if not white or not black:
            raise ChessTiebreakError(
                f"CSV row {line_number}: both players are required for a game."
            )
        if white.upper() == "BYE" or black.upper() == "BYE":
            raise ChessTiebreakError(
                f"CSV row {line_number}: use result 'bye' instead of a player named BYE."
            )
        if white == black:
            raise ChessTiebreakError(
                f"CSV row {line_number}: a player cannot play themselves."
            )

        white_points, black_points = points_for_result(result)
        games.append(Game(white, black, white_points, black_points, round_number))

    if not games:
        raise ChessTiebreakError("No completed games were found in the CSV input.")
    return games
