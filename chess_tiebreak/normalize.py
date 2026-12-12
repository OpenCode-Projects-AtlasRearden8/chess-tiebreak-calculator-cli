from __future__ import annotations

from .errors import ChessTiebreakError

_DASHES = str.maketrans({"–": "-", "—": "-", "−": "-", "½": "1/2"})


def clean_name(raw: str) -> str:
    return " ".join(raw.split())


def normalize_result(raw: str) -> str:
    """Return one of ``1-0``, ``0-1``, ``1/2-1/2``, or ``bye``."""
    value = raw.strip().lower().translate(_DASHES)
    value = "".join(value.split())
    if value in {"1-0", "white", "whitewins", "w"}:
        return "1-0"
    if value in {"0-1", "black", "blackwins", "b"}:
        return "0-1"
    if value in {"1/2-1/2", "0.5-0.5", "draw", "d", "tie"}:
        return "1/2-1/2"
    if value in {"bye", "bye1", "1bye"}:
        return "bye"
    raise ChessTiebreakError(
        f"Unsupported result {raw!r}. Use 1-0, 0-1, 1/2-1/2, or bye."
    )


def points_for_result(result: str) -> tuple[float, float]:
    if result == "1-0":
        return (1.0, 0.0)
    if result == "0-1":
        return (0.0, 1.0)
    if result == "1/2-1/2":
        return (0.5, 0.5)
    raise ChessTiebreakError(f"Result {result!r} does not describe a played game.")
