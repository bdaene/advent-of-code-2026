import pytest

from aoc_2026 import solve

DAY = 9

EXAMPLES = [
    # (part, example input, expected answer)
    (
        1,
        """\
...#..
......
F...F.
L..7..
......
...#..
""",
        290521,
    ),
    (
        1,
        """\
F-7
|#|
L-J
""",
        50104,
    ),
    (
        1,
        """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""",
        1853455,
    ),
    (
        2,
        """\
...#..
......
F...F.
L..7..
......
...#..
""",
        662985,
    ),
    (
        2,
        """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""",
        2663193,
    ),
]


@pytest.mark.parametrize(("part", "text", "expected"), EXAMPLES)
def test_example(part: int, text: str, expected: int) -> None:
    assert solve(DAY, part, text) == expected
