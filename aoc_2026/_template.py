"""Copy to aoc_2026/dayNN.py. Add part2 (or alias it) when it unlocks."""

Data = list[str]


def parse(text: str) -> Data:
    # Drops blank lines: adapt if the input uses them to separate sections.
    return [line.strip() for line in text.splitlines() if line.strip()]


def part1(data: Data) -> int:
    raise NotImplementedError
