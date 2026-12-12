# Chess Tiebreak Calculator

A small, offline command-line tool for chess club and scholastic tournament
directors. Import PGN or CSV results, calculate the standard tiebreaks, see a
plain-English explanation of every number, and export standings as Markdown or
JSON.

No accounts, no API keys, no internet connection, and no runtime dependencies.

Built by [Asdale Dynamics, LLC](#license).

## The problem it solves

Picture a volunteer director at a 28-player scholastic Swiss. Two players are
tied on 4/5. Before the trophies can be handed out, the director has to work
out Buchholz, median Buchholz, Sonneborn-Berger, and the head-to-head result.
Doing that by hand in a spreadsheet is slow, easy to mistype, and hard to
explain to a parent who asks why one child placed ahead of another.

This tool turns a finished results file into an auditable standings table in
seconds. The formulas are applied the same way every time, and the report
includes a short explanation of what each column means.

## What it does

- Imports `.pgn` files or simple `.csv` results.
- Calculates score, Buchholz, median Buchholz, Sonneborn-Berger, and
  head-to-head points.
- Sorts by score and then the tiebreaks you choose.
- Gives identical ranks to players whose selected tiebreaks are still equal.
- Explains every tiebreak in the Markdown and JSON output.
- Exports Markdown for a club noticeboard or JSON for another program.
- Runs entirely offline. No secrets, keys, or personal data are required.
- Includes an automated pytest suite.

## Requirements

- Python 3.10 or newer.
- `pytest` only if you want to run the test suite.
- No third-party runtime packages.

## Usage

Run these commands from this project folder. You do not need to install the
package first.

```bash
python3 -m chess_tiebreak examples/club-night.pgn
```

That prints a complete Markdown report to the terminal. The first rows look
like this:

```markdown
| Rank | Player | Score | BH | MBH | SB | H2H |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | Avery | 2.5 | 9 | 4.5 | 6 | 2 |
| 2 | Casey | 2.5 | 7 | 4 | 4.25 | 0 |
| 3 | Blake | 2.5 | 7 | 4 | 3.5 | 0 |
| 4 | Devon | 2 | 8 | 5 | 3 | 0 |
| 4 | Emery | 2 | 8 | 5 | 3 | 0 |
| 6 | Finley | 0.5 | 9 | 4.5 | 1.25 | 0 |
```

More copy-paste examples:

```bash
# Read the CSV sample and print JSON
python3 -m chess_tiebreak examples/club-night.csv --format json

# Write a Markdown standings sheet
python3 -m chess_tiebreak results.pgn --output standings.md

# Write JSON for a website or spreadsheet import
python3 -m chess_tiebreak results.csv --format json --output standings.json

# Sort ties by Sonneborn-Berger first, then Buchholz
python3 -m chess_tiebreak results.pgn --sort sonneborn-berger,buchholz

# Show every option
python3 -m chess_tiebreak --help
```

On Windows, use `py -m chess_tiebreak ...` if `python3` is not available.

### Optional install

You can install the package if you would rather use a short command:

```bash
python3 -m pip install -e .
chess-tiebreak examples/club-night.pgn
```

The editable install is optional. The `python3 -m chess_tiebreak` commands work
directly from this folder without it.

### Choose the tiebreak order

Score is always the first sort key. After that, the default order is:

1. Buchholz
2. Median Buchholz
3. Sonneborn-Berger
4. Head-to-head

Change it with `--sort` and a comma-separated list:

```bash
python3 -m chess_tiebreak results.pgn --sort head-to-head,buchholz
```

Accepted names are `buchholz`, `median-buchholz`, `sonneborn-berger`, and
`head-to-head`. Short aliases `bh`, `mbh`, `sb`, and `h2h` also work. Order
matters: the first named tiebreak is used first. Every tiebreak column is
still calculated and shown, even if it is not in the sort list.

### Save the report

Use `--output` (or `-o`) to write a file. Use `--format json` for JSON. If you
omit `--output`, the report goes to standard output, so you can also redirect
it with your shell:

```bash
python3 -m chess_tiebreak results.pgn > standings.md
python3 -m chess_tiebreak results.pgn --format json > standings.json
```

## Input formats

### PGN

A PGN file can contain many games. The importer reads the `White`, `Black`, and
`Result` tags. Move text is accepted but is not validated for chess legality.

```pgn
[Event "Sample Club Night"]
[Site "Local chess club"]
[Date "2026.11.14"]
[Round "1"]
[White "Avery"]
[Black "Blake"]
[Result "1-0"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 1-0
```

Supported results are `1-0`, `0-1`, and `1/2-1/2`. Unfinished games with a
`*` result are rejected because they cannot be scored reliably; export only
completed games.

A bye can be written with `BYE` as the opponent:

```pgn
[White "Avery"]
[Black "BYE"]
[Result "1-0"]

1-0
```

The player receives one bye point and no opponent is added to the tiebreak
calculations. The result tag on a bye is ignored for scoring.

### CSV

The CSV needs a header with `white`, `black`, and `result`. Header names are
case-insensitive. An optional `round` column is accepted and checked as a whole
number, but it does not change the calculations.

```csv
round,white,black,result
1,Avery,Blake,1-0
1,Casey,Devon,1-0
2,Avery,Casey,1/2-1/2
2,Blake,Devon,0-1
3,Avery,,bye
```

Accepted result values:

| Value | Meaning |
| --- | --- |
| `1-0`, `white`, `w` | White wins |
| `0-1`, `black`, `b` | Black wins |
| `1/2-1/2`, `0.5-0.5`, `draw`, `d`, `tie` | Draw |
| `bye` | The player in the white column gets one point |

For a bye, leave the black column empty or put `BYE` there. The player names
in the white and black columns must match exactly across rows, apart from
extra spacing. Names are case-sensitive, so `Avery` and `avery` count as two
different players.

Save the file as UTF-8. Blank rows are ignored.

### Input format detection

The tool uses the `.pgn` or `.csv` file extension when it can. For other file
names, it looks at the first non-blank character: a `[` means PGN, anything
else means CSV. You can always force a format:

```bash
python3 -m chess_tiebreak results.txt --input-format pgn
python3 -m chess_tiebreak exported-results --input-format csv
```

## Tiebreak rules used

**Score** is the total from wins (1), draws (0.5), losses (0), and byes (1).

**Buchholz (BH)** adds up the final scores of all opponents. A higher total
means a harder schedule. Byes add no opponent.

**Median Buchholz (MBH)** is Buchholz with the strongest and weakest opponent
scores removed. This reduces the effect of one unusually hard or easy game.
When a player has fewer than three opponents, all opponent scores are used.

**Sonneborn-Berger (SB)** adds each opponent's final score multiplied by the
points the player scored against that opponent. Beating a strong opponent is
worth more than beating a weak one; a draw is worth half the opponent's score.
Byes add nothing.

**Head-to-head (H2H)** adds the points a player scored only against other
players who finished on the same score. It measures direct encounters inside a
tied group. A player who did not meet anyone in that group receives zero. Byes
add nothing.

Players with the same score and the same values for all selected tiebreaks
share a rank. The next player receives the rank after the tie, so a table can
show ranks `1, 2, 3, 4, 4, 6`.

## Output

### Markdown

Markdown is the default. It includes a standings table, the selected sort
order, and a section explaining all four tiebreaks. It is ready to paste into a
club website, README, email, or tournament report.

### JSON

`--format json` produces structured data with:

- `generated_by`, `source`, and `game_count`
- `sort_order`
- `scoring`
- `tiebreaks`, including labels and descriptions
- `standings`, with every calculated tiebreak, games played, and byes
- `notes` about the tournament conventions

The JSON uses plain numeric values, so it is easy to load in Python, JavaScript,
or a spreadsheet tool.

## Tests

The test suite runs offline and covers PGN parsing, CSV parsing, all tiebreak
calculations, ranking, exports, byes, and the command-line interface.

```bash
python3 -m pytest
```

Expected result: all tests pass. No network access is used.

If you are starting from a fresh Python environment, install the test runner
once:

```bash
python3 -m pip install pytest
```

## Project layout

```text
chess_tiebreak/       Python package and CLI
examples/             Sample PGN and CSV results
tests/                pytest suite
idea.md               Product rationale and build decision
STATUS.md             Verification notes and known gaps
LICENSE               MIT license
pyproject.toml        Package metadata and pytest settings
```

## Limitations

This is a tiebreak calculator, not a pairing program. It does not create
pairings, validate chess moves, apply rating rules, or manage tournament
registration. It assumes the results file is complete and that player names
are spelled consistently.

The tool uses a simple club-friendly bye convention: one point and no opponent
for tiebreak purposes. It does not implement every FIDE unplayed-game
adjustment or custom bye value. It is also not designed for team events. Check
your event's regulations if you need a formally certified FIDE calculation.

## License

MIT License. See [LICENSE](LICENSE).

Copyright (c) 2026 Asdale Dynamics, LLC

Built and maintained by Asdale Dynamics, LLC.
