import re
from collections.abc import Generator
from functools import cache
from heapq import heapify, heappop, heappush

Room = list[str]
Data = Rooms = dict[str, tuple[Room, Room]]

ROOM = re.compile(r"Room \"(\w+)\":")


def parse(text: str) -> Data:
    rooms, room_name, room = {}, "", []
    for line in text.strip().splitlines():
        if m := ROOM.fullmatch(line):
            if room_name:
                rooms[room_name] = room
                room = []
            room_name = m.group(1)
        elif not line:
            continue
        else:
            room.append(line)

    if room_name:
        rooms[room_name] = room

    for room_name, room in rooms.items():
        rooms[room_name] = (room[: len(room) // 2], room[len(room) // 2 :])

    return rooms


Pos = tuple[int, int]
Distances = dict[Pos, dict[Pos, int]]

DIRECTIONS = ((0, 1), (-1, 0), (0, -1), (1, 0))


def gen_neighbors(pos: Pos) -> Generator[Pos]:
    row, col = pos
    for dr, dc in DIRECTIONS:
        yield row + dr, col + dc


def get_distances_0(room: Room) -> Distances:
    n = len(room)
    # Rooms are squares with entries in the middle of each side
    distances = {}
    for entry in ((n // 2, 0), (0, n // 2), (n - 1, n // 2), (n // 2, n - 1)):
        entry_distances = {}
        to_visit = [(row, col) for row, col in gen_neighbors(entry) if 0 < row < n - 1 and 0 < col < n - 1]
        visited, distance = {entry}, 1
        while to_visit:
            next_to_visit = []
            distance += 1
            for pos in to_visit:
                for pos_ in gen_neighbors(pos):
                    row_, col_ = pos_
                    if not (0 <= row_ < n and 0 <= col_ < n):
                        entry_distances[(row_, col_)] = distance
                        continue
                    if pos_ in visited or room[row_][col_] != ".":
                        continue
                    visited.add(pos_)
                    next_to_visit.append(pos_)
            to_visit = next_to_visit
        distances[entry] = entry_distances
    return distances


INF = 10**100


def part1(rooms: Rooms, max_level: int = 6) -> int:
    distances_0 = {
        room_name: get_distances_0(mundane_room) for room_name, (recursive_room, mundane_room) in rooms.items()
    }
    n = len(rooms["T"][0])

    @cache
    def get_distances(entry: Pos, level: int, room_name: str) -> dict[Pos, int]:
        if level == 0:
            return distances_0[room_name][entry]

        size, lower_size = n ** (level + 1), n**level
        to_visit = [(0, entry)]
        visited, distances = {entry: 0}, {}
        while to_visit:
            distance, pos = heappop(to_visit)
            if visited[pos] < distance:
                continue
            row, col = pos
            r_row, l_row = divmod(row, lower_size)
            r_col, l_col = divmod(col, lower_size)
            lower_distances = get_distances((l_row, l_col), level - 1, rooms[room_name][0][r_row][r_col])
            for (l_row_, l_col_), d in lower_distances.items():
                row_ = r_row * lower_size + l_row_
                col_ = r_col * lower_size + l_col_
                pos_ = (row_, col_)
                distance_ = distance + d
                if visited.get(pos_, INF) <= distance_:
                    continue
                visited[pos_] = distance_
                if not (0 <= row_ < size and 0 <= col_ < size):
                    distances[pos_] = distance_
                else:
                    heappush(to_visit, (distance_, pos_))

        return distances

    def get_min_distance_to_left_border() -> int:
        max_size = n ** (max_level + 1)
        entries = [(row, max_size - 1) for row in range(n // 2, max_size, n)]
        if max_level == 0:
            return (
                min(
                    distance
                    for entry in entries
                    for (row, col), distance in distances_0["T"][entry].items()
                    if col == -1
                )
                - 1
            )

        size, lower_size = n ** (max_level + 1), n**max_level
        to_visit = [(max_size, 0, entry) for entry in entries]
        heapify(to_visit)
        visited = {entry: 0 for entry in entries}
        while to_visit:
            estimate, distance, pos = heappop(to_visit)
            if visited.get(pos, INF) < distance:
                continue
            row, col = pos
            if not (0 <= row < size and 0 <= col < size):
                if col < 0:
                    return distance - 1
                else:
                    continue
            r_row, l_row = divmod(row, lower_size)
            r_col, l_col = divmod(col, lower_size)
            lower_distances = get_distances((l_row, l_col), max_level - 1, rooms["T"][0][r_row][r_col])
            for (l_row_, l_col_), d in lower_distances.items():
                row_ = r_row * lower_size + l_row_
                col_ = r_col * lower_size + l_col_
                pos_ = (row_, col_)
                distance_ = distance + d
                if visited.get(pos_, INF) <= distance_:
                    continue
                visited[pos_] = distance_
                heappush(to_visit, (col_ + distance_, distance_, pos_))

        raise ValueError("No path found")

    return get_min_distance_to_left_border()
