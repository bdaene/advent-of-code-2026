import pytest

from aoc_2026 import solve

DAY = 12

ROOMS = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""


EXAMPLES = [
    # (part, example input, expected answer)
    (1, ROOMS, {"max_level": 0}, 6),
    (1, ROOMS, {"max_level": 1}, 40),
    (1, ROOMS, {"max_level": 9}, 19472200),
]


@pytest.mark.parametrize(("part", "text", "kwargs", "expected"), EXAMPLES)
def test_example(part: int, text: str, kwargs: dict, expected: int) -> None:
    assert solve(DAY, part, text, **kwargs) == expected
