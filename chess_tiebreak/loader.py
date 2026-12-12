from __future__ import annotations

from pathlib import Path

from .csv_results import parse_csv
from .errors import ChessTiebreakError
from .models import Game
from .pgn import parse_pgn


def detect_format(path: Path, text: str) -> str:
    suffix = path.suffix.casefold()
    if suffix == ".pgn":
        return "pgn"
    if suffix == ".csv":
        return "csv"
    first = text.lstrip("\ufeff \t\r\n")[:1]
    return "pgn" if first == "[" else "csv"


def load_games(path: str | Path, input_format: str = "auto") -> list[Game]:
    source = Path(path)
    try:
        text = source.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ChessTiebreakError(
            f"{source} is not valid UTF-8 text. Save it as UTF-8 and try again."
        ) from exc

    if input_format == "auto":
        input_format = detect_format(source, text)
    if input_format == "pgn":
        return parse_pgn(text)
    if input_format == "csv":
        return parse_csv(text)
    raise ChessTiebreakError(f"Unknown input format {input_format!r}.")
