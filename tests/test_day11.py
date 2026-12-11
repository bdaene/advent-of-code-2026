import pytest

from aoc_2026 import solve
from aoc_2026.day11 import parse, part2_fast, part2_slow

DAY = 11

OPERATIONS = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

EXAMPLES = [
    # (part, example input, expected answer)
    (1, OPERATIONS, 3545),
    (2, OPERATIONS, 40),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected


def test_part2_fast():
    operations = parse(OPERATIONS)
    assert part2_fast(operations) == part2_slow(operations)
