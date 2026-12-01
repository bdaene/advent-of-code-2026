# Advent of Code 2026

Solutions for [Advent of Code 2026](https://adventofcode.com/2026): 12 days, 2 parts each.

## Setup

```sh
uv sync
uv run pre-commit install
```

## Inputs

Save each day's puzzle input (shared by both parts) as `data/dayNN.txt`, e.g. `data/day04.txt`.
They are personal and git-ignored.

## Run

```sh
uv run main.py 4        # all implemented parts of day 4
uv run main.py 4 2      # day 4, part 2
uv run main.py 4 2 -i some_file.txt
```

## Adding a day

Copy `aoc_2026/_template.py` to `aoc_2026/dayNN.py`. It defines:

- `parse(text: str) -> Data`, plus an optional `parse_partN(text)` override when a part needs different parsing;
- `part1(data)`, `part2(data)`. Parts that share logic alias or call each other (`part2 = part1`, or a
  shared helper with different arguments).

Copy `tests/_template.py` to `tests/test_dayNN.py`, set `DAY`, and add the examples from the puzzle text.

## Checks

```sh
uv run pytest
uv run ruff check . && uv run ruff format .
uv run pre-commit run --all-files
```
