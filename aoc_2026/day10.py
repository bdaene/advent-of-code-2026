from collections.abc import Iterable
from heapq import heappop, heappush

Region = list[str]
Data = list[Region]
Pos = tuple[int, int]


def parse(text: str) -> Data:
    regions, region = [], []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            regions.append(region)
            region = []
        else:
            region.append(line)

    if region:
        regions.append(region)

    return regions


DIRECTIONS = {"R": (0, 1), "U": (-1, 0), "L": (0, -1), "D": (1, 0)}


def get_distance_to_shelters(region: Region) -> list[list[int]]:
    inf = sum(len(line) for line in region) + 1
    shelters = tuple((row, col) for row, line in enumerate(region) for col, cell in enumerate(line) if cell == "S")
    distances = [[inf] * len(line) for line in region]
    distance, to_visit = 0, set(shelters)
    while to_visit:
        next_to_visit = set()
        for row, col in to_visit:
            if distances[row][col] < inf:
                continue
            distances[row][col] = distance
            for dr, dc in DIRECTIONS.values():
                row_, col_ = row + dr, col + dc
                if region[row_][col_] != "#":
                    next_to_visit.add((row_, col_))
        to_visit = next_to_visit
        distance += 1

    return distances


def solve(region: Region, robots: Iterable[Pos]) -> str:
    start = tuple(robots)
    assert all(region[row][col] == "@" for row, col in start)

    distances = get_distance_to_shelters(region)

    heap = [(max(distances[r][c] for r, c in start), 0, "", start)]
    visited = {start: 0}
    while heap:
        _, length, instructions, robots = heappop(heap)
        if length > visited[robots]:
            continue
        if all(region[row][col] == "S" for row, col in robots):
            return instructions

        for instruction, (dr, dc) in DIRECTIONS.items():
            next_robots = tuple(
                (row + dr, col + dc) if region[row + dr][col + dc] != "#" else (row, col) for row, col in robots
            )
            next_length = length + 1
            if next_length >= visited.get(next_robots, float("inf")):
                continue
            visited[next_robots] = next_length
            next_distance = max(distances[r][c] for r, c in next_robots)
            heappush(
                heap,
                (next_distance + next_length, next_length, instructions + instruction, next_robots),
            )

    raise ValueError("No path to send all robots to shelters")


def part1(data: Data) -> int:
    total = 1
    for region in data:
        distances = get_distance_to_shelters(region)
        robots = [(row, col) for row, line in enumerate(region) for col, cell in enumerate(line) if cell == "@"]
        total *= sum(distances[row][col] for row, col in robots)
    return total


def part2(data: Data) -> int:
    total = 1
    for region in data:
        robots = [(row, col) for row, line in enumerate(region) for col, cell in enumerate(line) if cell == "@"]
        instructions = solve(region, robots)
        region_total = len(instructions)
        print(region_total, instructions)
        total *= region_total
    return total
