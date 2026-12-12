from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Game:
    """One completed game or one one-point bye.

    For a bye, ``black`` is ``None`` and ``white`` is the player who received
    the bye. The bye awards one game point and has no opponent.
    """

    white: str
    black: str | None
    white_points: float
    black_points: float
    round: int | None = None

    @property
    def is_bye(self) -> bool:
        return self.black is None

    @property
    def result_code(self) -> str:
        if self.is_bye:
            return "bye"
        if self.white_points == 1.0 and self.black_points == 0.0:
            return "1-0"
        if self.white_points == 0.0 and self.black_points == 1.0:
            return "0-1"
        if self.white_points == 0.5 and self.black_points == 0.5:
            return "1/2-1/2"
        return f"{self.white_points:g}-{self.black_points:g}"

    def points_for(self, player: str) -> float:
        if player == self.white:
            return self.white_points
        if self.black is not None and player == self.black:
            return self.black_points
        raise KeyError(f"{player!r} did not play in this game")

    def opponent_of(self, player: str) -> str | None:
        if player == self.white:
            return self.black
        if self.black is not None and player == self.black:
            return self.white
        raise KeyError(f"{player!r} did not play in this game")


@dataclass(frozen=True)
class PlayerStanding:
    rank: int
    name: str
    score: float
    buchholz: float
    median_buchholz: float
    sonneborn_berger: float
    head_to_head: float
    games_played: int
    byes: int


@dataclass(frozen=True)
class TournamentReport:
    players: list[PlayerStanding]
    game_count: int
    sort_order: tuple[str, ...]
    source: str | None = None
