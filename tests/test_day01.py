import pytest

from aoc_2026 import solve

DAY = 1

DATA = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

EXAMPLES = [
    # (part, example input, expected answer)
    (1, DATA, 186276),
    (2, DATA, 193050),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected
