import pytest

from aoc_2026 import solve

DAY = 6

EXAMPLES = [
    # (part, example input, expected answer)
    (
        1,
        """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""",
        {},
        6,
    ),
    (
        2,
        """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""",
        {"anchors": {1: (11, 20), 2: (10, 22), 3: (12, 20)}, "target": 7},
        (12, 22),
    ),
]


@pytest.mark.parametrize(("part", "text", "kwargs", "expected"), EXAMPLES)
def test_example(part: int, text: str, kwargs, expected: int) -> None:
    assert solve(DAY, part, text, **kwargs) == expected
