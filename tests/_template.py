"""Copy to tests/test_dayNN.py and set DAY."""

import pytest

from aoc_2026 import solve

DAY = 0

EXAMPLES = [
    # (part, example input, expected answer)
    (
        1,
        """\
paste example here
""",
        0,
    ),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected
