from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .errors import ChessTiebreakError
from .export import render
from .loader import load_games
from .tiebreak import DEFAULT_SORT, TIEBREAKS, compute_standings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chess-tiebreak",
        description=(
            "Calculate chess tournament standings and four standard tiebreaks "
            "from a PGN or CSV file. Works offline."
        ),
        epilog=(
            "Examples:\n"
            "  python -m chess_tiebreak examples/club-night.pgn\n"
            "  python -m chess_tiebreak examples/club-night.csv --format json "
            "--output standings.json\n"
            "  python -m chess_tiebreak results.pgn --sort buchholz,"
            "sonneborn-berger --output standings.md\n"
            "\n"
            "Tiebreak names: buchholz, median-buchholz, sonneborn-berger, "
            "head-to-head.\n"
            "Aliases: bh, mbh, sb, h2h."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="Path to a .pgn or .csv results file.")
    parser.add_argument(
        "--format",
        dest="output_format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format. Default: markdown.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write the report to this file instead of standard output. Use - for stdout.",
    )
    parser.add_argument(
        "--sort",
        metavar="LIST",
        help=(
            "Comma-separated tiebreak order after score. Default: "
            + ",".join(DEFAULT_SORT)
            + "."
        ),
    )
    parser.add_argument(
        "--input-format",
        choices=("auto", "pgn", "csv"),
        default="auto",
        help="Input format. Default: auto, using the file extension or first line.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        games = load_games(args.input, args.input_format)
        report = compute_standings(
            games,
            sort_order=args.sort,
            source=Path(args.input).name,
        )
        output = render(report, args.output_format)
        if args.output and args.output != "-":
            Path(args.output).write_text(output, encoding="utf-8")
        else:
            sys.stdout.write(output)
    except (ChessTiebreakError, OSError) as exc:
        print(f"chess-tiebreak: error: {exc}", file=sys.stderr)
        return 2

    return 0


def list_tiebreak_labels() -> str:
    return ", ".join(info.label for info in TIEBREAKS.values())
