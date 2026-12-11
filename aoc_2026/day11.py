import re

Operation = tuple[int, str, str | None, int | None]
Data = list[Operation]

OPERATION = re.compile(r"acc = (acc|[+-]?\d+) ([+-]) (acc|[+-]?\d+)(?: if acc ([<>]) ([+-]?\d+))?")


def parse(text: str) -> Data:
    operations = []
    for line in text.splitlines():
        if m := OPERATION.match(line):
            a, op, b, cond, limit = m.groups()
            if op == "+":
                a, b = b, a
            a = int(a)
            assert b == "acc"
            limit = None if limit is None else int(limit)
            assert (limit is None) == (cond is None)
            operations.append((a, op, cond, limit))

    return operations


def part1(data: Data, acc: int = 2026) -> int:
    for a, op, cond, limit in data:
        if cond == "<" and not (acc < limit):
            continue
        if cond == ">" and not (acc > limit):
            continue
        if op == "+":
            acc = a + acc
        elif op == "-":
            acc = a - acc
        else:
            raise ValueError(f"Unknown op: {op}")

    return acc


def part2_slow(data: Data, acc: int = 2026) -> int:
    accs = {acc}
    for a, op, cond, limit in reversed(data):
        new_accs = set()
        for acc in accs:
            if cond is not None and not ((cond == "<" and acc < limit) or (cond == ">" and acc > limit)):
                new_accs.add(acc)
            if op == "+":
                prev_acc = acc - a
            elif op == "-":
                prev_acc = a - acc
            else:
                raise ValueError(f"Unknown op: {op}")
            if cond is None or ((cond == "<" and prev_acc < limit) or (cond == ">" and prev_acc > limit)):
                new_accs.add(prev_acc)
        accs = new_accs

    return len(accs)


def merge(ranges: list[range]) -> list[range]:
    ranges.sort(key=lambda r: r.start)

    merged_ranges = []
    for r in ranges:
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
    for a, op, cond, limit in reversed(data):
        new_accs = []
        for acc in accs:
            if limit is not None:
                if cond == "<":
                    new_accs.append(range(max(limit, acc.start), acc.stop))
                elif cond == ">":
                    new_accs.append(range(acc.start, min(limit + 1, acc.stop)))
                else:
                    raise RuntimeError(f"Invalid cond: {cond, limit}")
            if op == "+":
                prev_acc = range(acc.start - a, acc.stop - a)
            elif op == "-":
                prev_acc = range(a - acc.stop + 1, a - acc.start + 1)
            else:
                raise ValueError(f"Unknown op: {op}")
            if limit is None:
                new_accs.append(prev_acc)
            elif cond == "<":
                new_accs.append(range(prev_acc.start, min(limit, prev_acc.stop)))
            elif cond == ">":
                new_accs.append(range(max(limit + 1, prev_acc.start), prev_acc.stop))
            else:
                raise RuntimeError(f"Invalid cond: {cond, limit}")

        accs = merge(new_accs)

    return sum(map(len, accs))


part2 = part2_fast
