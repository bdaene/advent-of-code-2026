import re
from collections.abc import Callable, Generator
from functools import partial
from itertools import chain, islice


def append(value: int, *, digits: int) -> int:
    return int(f"{value}{digits}")


def mul(value: int, *, factor: int) -> int:
    return value * factor


def div(value: int, *, factor: int) -> int:
    return value // factor


def replace(value: int, *, from_digits: int, to_digits: int) -> int:
    return int(str(value).replace(str(from_digits), str(to_digits)))


def to_oct(value: int) -> int:
    return int(f"{value:o}")


def backspace(value: int) -> int:
    return value // 10


Button = Callable[[int], int]

BUTTON_PATTERN = re.compile(r"\[(?:(\d+)|\*(\d+)|/(\d+)|(\d+)->(\d+)|(oct)|(bksp))\]")


def parse_button(string: str) -> Button:
    match = BUTTON_PATTERN.fullmatch(string)
    if match is None:
        raise ValueError(f"Invalid button: {string}")
    digits, mul_factor, div_factor, from_digits, to_digits, is_oct, is_bksp = match.groups()
    if digits is not None:
        return partial(append, digits=int(digits))
    if mul_factor is not None:
        return partial(mul, factor=int(mul_factor))
    if div_factor is not None:
        return partial(div, factor=int(div_factor))
    if from_digits is not None:
        return partial(replace, from_digits=int(from_digits), to_digits=int(to_digits))
    if is_oct:
        return to_oct
    return backspace


Data = list[Button]


def parse(text: str) -> Data:
    return [parse_button(button) for button in text.split()]


def gen_values(buttons: Data, limit: int | None = None) -> Generator[set[int]]:
    values = set()
    new_values = {0}
    while new_values:
        new_values = {button(value) for button in buttons for value in new_values}
        new_values = {value for value in new_values - values if (limit is None or value < limit)}
        yield new_values
        values |= new_values


def part1(data: Data) -> int:
    return sum(chain.from_iterable(islice(gen_values(data), 3)))


def part2(data: Data) -> int:
    return sum(chain.from_iterable(gen_values(data, limit=10**4)))
