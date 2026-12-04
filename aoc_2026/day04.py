Data = list[str]


def parse(text: str) -> Data:
    return [line.strip() for line in text.splitlines() if line.strip()]


def find_repeat_length(barcode: str) -> int:
    for length in range(1, len(barcode)):
        if all(len(set(barcode[o::length]) - {"?"}) <= 1 for o in range(length)):
            return length
    return len(barcode)


def part1(data: Data) -> int:
    return sum(find_repeat_length(barcode) for barcode in data)


def part2(data: Data) -> int:
    return find_repeat_length("".join(data))
