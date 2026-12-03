Data = list[str]


def parse(text: str) -> Data:
    return [line.strip() for line in text.splitlines() if line.strip()]


def part1(data: Data) -> int:
    height = len(data)
    total = 0
    for row, line in enumerate(data):
        seen = []
        for col, cell in enumerate(line):
            if cell != "#":
                continue
            for left_col in reversed(seen):
                if (bottom_row := row + (col - left_col)) >= height:
                    break
                bottom_line = data[bottom_row]
                if bottom_line[col] == "#" and bottom_line[left_col] == "#":
                    total += 1
            seen.append(col)

    return total


def part2(data: Data) -> int:
    height, width = len(data), len(data[0])
    total, seen = 0, []
    for row, line in enumerate(data):
        for col, cell in enumerate(line):
            if cell != "#":
                continue
            for top_row, left_col in seen:
                if left_col >= col:
                    continue
                dr, dc = row - top_row, col - left_col
                bottom_row, bottom_col = top_row + dc, left_col - dr
                if 0 <= bottom_row < height and 0 <= bottom_col < width and data[bottom_row][bottom_col] == "#":
                    right_row, right_col = bottom_row + dr, bottom_col + dc
                    if 0 <= right_row < height and 0 <= right_col < width and data[right_row][right_col] == "#":
                        total += 1
            seen.append((row, col))

    return total
