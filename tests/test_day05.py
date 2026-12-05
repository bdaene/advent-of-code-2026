import pytest

from aoc_2026 import solve

DAY = 5

EXAMPLES = [
    # (part, example input, expected answer)
    (
        1,
        """\
[9] [*9] [/2] [1->9] [oct] [bksp]
""",
        4268,
    ),
    (
        2,
        """\
[9] [*9] [/2] [1->9] [oct] [bksp]
""",
        35332647,
    ),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected
