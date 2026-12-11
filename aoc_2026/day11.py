import re
from collections.abc import Generator, Iterable
from dataclasses import dataclass
from typing import Literal

OPERATION = re.compile(r"acc = (?:acc \+ ([+-]?\d+)|([+-]?\d+) - acc)(?: if acc ([<>]) ([+-]?\d+))?")


@dataclass(frozen=True)
class Condition:
    less_than: bool  # True for "acc < limit", False for "acc > limit"
    limit: int

    def check(self, value: int) -> bool:
        return value < self.limit if self.less_than else value > self.limit

    def split(self, values: range) -> tuple[range, range]:
        """Split values into (passing, failing)."""
        threshold = self.limit if self.less_than else self.limit + 1
        below = range(values.start, min(values.stop, threshold))
        above = range(max(values.start, threshold), values.stop)
        return (below, above) if self.less_than else (above, below)


@dataclass(frozen=True)
class Operation:
    argument: int
    sign: Literal[1, -1]  # acc = argument + sign * acc
    condition: Condition | None

    @classmethod
    def from_str(cls, string: str) -> Operation:
        if not (m := OPERATION.fullmatch(string)):
            raise ValueError(f"Invalid operation: {string}")

        plus_arg, minus_arg, cond, limit = m.groups()
        argument, sign = (int(plus_arg), 1) if plus_arg is not None else (int(minus_arg), -1)
        condition = None if cond is None else Condition(less_than=cond == "<", limit=int(limit))
        return cls(argument=argument, sign=sign, condition=condition)

    def apply(self, value: int) -> int:
        if self.condition is not None and not self.condition.check(value):
            return value
        return self.argument + self.sign * value

    def reverse_apply(self, value: int) -> Generator[int]:
        prev_value = self.sign * (value - self.argument)

        if self.condition is None or self.condition.check(prev_value):
            yield prev_value
        if self.condition is not None and not self.condition.check(value):
            yield value

    def reverse_apply_range(self, values: range) -> Generator[range]:
        if self.sign == 1:
            prev_values = range(values.start - self.argument, values.stop - self.argument)
        else:
            prev_values = range(self.argument - values.stop + 1, self.argument - values.start + 1)

        if self.condition is None:
            yield prev_values
            return
        _, not_applied = self.condition.split(values)
        applied, _ = self.condition.split(prev_values)
        yield not_applied
        yield applied


Data = list[Operation]


def parse(text: str) -> Data:
    return [Operation.from_str(line) for line in text.strip().splitlines()]


def part1(data: Data, acc: int = 2026) -> int:
    for operation in data:
        acc = operation.apply(acc)
    return acc


def part2_slow(data: Data, acc: int = 2026) -> int:
    accs = {acc}
    for operation in reversed(data):
        accs = {prev_acc for acc in accs for prev_acc in operation.reverse_apply(acc)}
    return len(accs)


def merge(ranges: Iterable[range]) -> list[range]:
    merged_ranges = []
    for r in sorted(ranges, key=lambda r_: r_.start):
        if r.start >= r.stop:
            continue
        if not merged_ranges or r.start > merged_ranges[-1].stop:
            merged_ranges.append(r)
            continue
        p = merged_ranges.pop()
        merged_r = range(p.start, max(p.stop, r.stop))
        merged_ranges.append(merged_r)

    return merged_ranges


def part2_fast(data: Data, acc: int = 2026) -> int:
    accs = [range(acc, acc + 1)]
    for operation in reversed(data):
        accs = merge(prev_acc for acc in accs for prev_acc in operation.reverse_apply_range(acc))
    return sum(map(len, accs))


part2 = part2_fast
