from collections import Counter
from heapq import nlargest, nsmallest
from math import prod

Data = list[int]


def parse(text: str) -> Data:
    return [int(line) for line in text.splitlines()]


def part1(data: Data) -> int:
    count = Counter(data)
    ids = nlargest(3, count, key=count.__getitem__)
    return prod(ids)


def part2(data: Data) -> int:
    count = Counter(data)
    ids = nsmallest(3, count, key=count.__getitem__)
    return prod(ids)
