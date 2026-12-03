import pytest

from aoc_2026 import solve

DAY = 2

EXAMPLES = [
    # (part, example input, expected answer)
    (1, """\
obbvb
""", 16),
    (1, """\
roygbv
""", 11),
    (1, """\
vbgyor
""", 30),
    (1, """\
vvvvvv
""", 35),
    (2, """\
rrr
""", 18),
    (2, """\
y
""", 2),
    (2, """\
rybryb
""", 32),
    (2, """\
vrvbvg
""", 33),
    (2, """\
groovyyoyo
""", 55),
    (2, """\
roygbvroygbvroygbv
""", 103),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected
