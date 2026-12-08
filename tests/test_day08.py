import pytest

from aoc_2026 import solve
from aoc_2026.day08 import Parameters, get_password, get_password_fast

DAY = 8


EXAMPLES = [
    # (part, example input, expected answer)
    (
        1,
        """\
Seed: abcde
Password start: 60
Password length: 8
""",
        "dceacbed",
    ),
    (
        2,
        """\
Seed: abcde
Password start: 60
Password length: 8
""",
        "edebcaac",
    ),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: str) -> None:
    assert solve(DAY, part, text) == expected


@pytest.mark.parametrize(
    ("parameters",),
    [
        (Parameters(seed="abc", start=0, length=20),),
        # (Parameters(seed="a", start=145, length=5),), # The word cannot be constructed for a seed of length 1
        (Parameters(seed="abcde", start=60, length=8),),
    ],
)
def test_password_fast(parameters: Parameters):
    assert get_password_fast(parameters) == get_password(parameters)
