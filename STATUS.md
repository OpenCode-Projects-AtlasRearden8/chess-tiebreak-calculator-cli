# STATUS

## What was built

`chess-tiebreak` is a small offline Python CLI for chess club and scholastic
tournament directors. It reads completed games from PGN or CSV, calculates
standard tournament standings, and exports Markdown or JSON.

Implemented features:

- PGN import using `White`, `Black`, and `Result` tags, including `BYE`
  opponents.
- CSV import with case-insensitive `white`, `black`, and `result` headers plus
  an optional `round` column.
- Standard scoring: win 1, draw 0.5, loss 0, bye 1.
- Buchholz, median Buchholz, Sonneborn-Berger, and head-to-head calculations.
- Configurable sort order with aliases (`bh`, `mbh`, `sb`, `h2h`).
- Shared ranks when score and all selected tiebreaks are equal.
- Plain-English explanations in Markdown and JSON output.
- Markdown and JSON output to stdout or a file.
- Friendly validation errors for malformed PGN, CSV, and CLI input.
- Sample PGN and CSV files with six fictional players.
- pytest suite, README, MIT license, and Asdale Dynamics, LLC credit.

## How to run

From this project folder:

```bash
python3 -m chess_tiebreak examples/club-night.pgn
python3 -m chess_tiebreak examples/club-night.csv --format json
python3 -m chess_tiebreak examples/club-night.pgn --sort sonneborn-berger,buchholz --output standings.md
python3 -m pytest
```

Optional editable install:

```bash
python3 -m pip install -e .
chess-tiebreak examples/club-night.pgn
```

Show all options:

```bash
python3 -m chess_tiebreak --help
```

## Verification results

- `python3 -m pytest`: **37 passed** in 0.33 seconds. No network access.
- `python3 -m compileall -q chess_tiebreak`: completed without errors.
- Markdown CLI run against `examples/club-night.pgn`: completed with rank 1
  Avery (2.5), rank 2 Casey (2.5), rank 3 Blake (2.5), tied ranks 4 for Devon
  and Emery (2.0), and rank 6 Finley (0.5).
- JSON CLI run against `examples/club-night.csv`: valid JSON with 12 games and
  all four tiebreak values.
- Editable package build/install in a temporary virtual environment succeeded
  using `pip install -e . --no-deps --no-build-isolation`.
- Installed `chess-tiebreak --version` reported `chess-tiebreak 0.1.0`, and the
  installed command produced valid JSON standings.
- Checked that LICENSE contains the exact line
  `Copyright (c) 2026 Asdale Dynamics, LLC` and that README credits Asdale
  Dynamics, LLC.
- No API keys, secrets, personal data, remote repositories, or GitHub Actions
  workflows were added.

## Known gaps

- This is not pairing software. It does not create pairings, validate legal
  moves, calculate ratings, or manage registrations.
- Byes are fixed at one point and are excluded from opponent-based tiebreaks.
  Custom bye values and every FIDE unplayed-game adjustment are not supported.
- Head-to-head is calculated as points against players on the same final score.
  It does not implement special tournament regulations for incomplete tied
  groups.
- Player names are matched exactly after whitespace cleanup. `Avery` and
  `avery` are treated as different players.
- The optional `round` CSV column is validated but not used in calculations.
- No web interface, database, or team-event support is included.
