import re
from functools import cache
from heapq import heappop, heappush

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


# A door is a (side, index) pair: the index-th level-0 door along that side of a room.
# Both rooms sharing a border see the same doors, so crossing a border costs 1 step.
Door = tuple[int, int]
Distances = dict[Door, int]

LEFT, TOP, RIGHT, BOTTOM = range(4)
DIRECTIONS = ((0, -1), (-1, 0), (0, 1), (1, 0))  # indexed by side


def opposite(side: int) -> int:
    return side ^ 2


def get_distances_0(room: Room) -> dict[Door, Distances]:
    n = len(room)
    # Mundane rooms are squares with a door in the middle of each side
    door_cells = {
        (n // 2, 0): (LEFT, 0),
        (0, n // 2): (TOP, 0),
        (n // 2, n - 1): (RIGHT, 0),
        (n - 1, n // 2): (BOTTOM, 0),
    }
    distances = {}
    for start, door in door_cells.items():
        door_distances = {}
        to_visit, visited, distance = [start], {start}, 0
        while to_visit:
            next_to_visit = []
            distance += 1
            for row, col in to_visit:
                for dr, dc in DIRECTIONS:
                    pos = row + dr, col + dc
                    if not (0 <= pos[0] < n and 0 <= pos[1] < n) or pos in visited or room[pos[0]][pos[1]] != ".":
                        continue
                    visited.add(pos)
                    next_to_visit.append(pos)
                    if pos in door_cells:
                        door_distances[door_cells[pos]] = distance
            to_visit = next_to_visit
        distances[door] = door_distances
    return distances


def part1(rooms: Rooms, max_level: int = 9) -> int:
    distances_0 = {room_name: get_distances_0(mundane_room) for room_name, (_, mundane_room) in rooms.items()}
    n = len(rooms["T"][0])

    @cache
    def get_distances(level: int, room_name: str, entry: Door | None) -> Distances:
        """Distances from the entry door (or from all right doors at once if None) to the other doors."""
        if level == 0:
            distances = distances_0[room_name][entry or (RIGHT, 0)]
            return {door: d for door, d in distances.items() if entry or door[0] != RIGHT}

        grid, lower = rooms[room_name][0], n ** (level - 1)
        to_visit, visited, distances = [], {}, {}

        def reach(r_row: int, r_col: int, side: int, index: int, distance: int) -> None:
            # Reached a door of sub-room (r_row, r_col): cross it into the neighbor or leave this room
            dr, dc = DIRECTIONS[side]
            r_row_, r_col_ = r_row + dr, r_col + dc
            if 0 <= r_row_ < n and 0 <= r_col_ < n:
                node = (r_row_, r_col_, opposite(side), index)
                if visited.get(node, distance + 2) > distance + 1:
                    visited[node] = distance + 1
                    heappush(to_visit, (distance + 1, node))
                return
            if entry is None and side == RIGHT:
                return
            door = (side, (r_row if side in (LEFT, RIGHT) else r_col) * lower + index)
            if door != entry and distances.get(door, distance + 1) > distance:
                distances[door] = distance

        if entry is None:
            for r_row in range(n):
                for (side, index), d in get_distances(level - 1, grid[r_row][n - 1], None).items():
                    reach(r_row, n - 1, side, index, d)
        else:
            side, index = entry
            r_index, l_index = divmod(index, lower)
            r_row, r_col = {LEFT: (r_index, 0), TOP: (0, r_index), RIGHT: (r_index, n - 1), BOTTOM: (n - 1, r_index)}[
                side
            ]
            node = (r_row, r_col, side, l_index)
            visited[node] = 0
            to_visit.append((0, node))

        while to_visit:
            distance, node = heappop(to_visit)
            if visited[node] < distance:
                continue
            r_row, r_col, side, index = node
            for (side_, index_), d in get_distances(level - 1, grid[r_row][r_col], (side, index)).items():
                reach(r_row, r_col, side_, index_, distance + d)

        return distances

    return min(d for (side, _), d in get_distances(max_level, "T", None).items() if side == LEFT)
