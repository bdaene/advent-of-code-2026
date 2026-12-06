from collections import defaultdict
from collections.abc import Iterable
from itertools import count

Data = frozendict[int, set[int]]


def parse(text: str) -> Data:
    connections = defaultdict(set)

    for line in text.strip().splitlines():
        light, _, connected_lights = line.strip().partition("-")
        light, connected_lights = int(light), list(map(int, connected_lights.split(",")))
        connections[light].update(connected_lights)
        for connected_light in connected_lights:
            connections[connected_light].add(light)
    return frozendict(connections)


def get_distances(connections: Data) -> dict[int, int]:
    # The graph is a square grid, so internal lights have 4 connections, while border have 3 and corner 2
    border_lights = {light for light, connected_lights in connections.items() if len(connected_lights) < 4}

    distance, distances = 0, {}
    while border_lights:
        new_border_lights = set()
        for light in border_lights:
            distances[light] = distance
        for light in border_lights:
            for connected_light in connections[light]:
                if connected_light not in distances:
                    new_border_lights.add(connected_light)
        distance += 1
        border_lights = new_border_lights

    return distances


def part1(data: Data) -> int:
    distances = get_distances(data)
    max_distance = max(distances.values())
    return next(light for light, distance in distances.items() if distance == max_distance)


def get_coordinates(connections: Data) -> dict[int, tuple[int, int]]:
    corners = {light for light, connected_lights in connections.items() if len(connected_lights) == 2}
    light = next(iter(corners))
    next_light = next(iter(connections[light]))
    first_row = [light, next_light]
    while len(connections[next_light]) == 3:
        next_next_light = next(
            connected_light
            for connected_light in connections[next_light]
            if connected_light != light and len(connections[connected_light]) < 4
        )
        first_row.append(next_next_light)
        light, next_light = next_light, next_next_light

    coordinates = {}
    for x in count():
        for y, light in enumerate(first_row):
            coordinates[light] = (x, y)
        if len(coordinates) == len(connections):
            break
        first_row = [
            next(connected_light for connected_light in connections[light] if connected_light not in coordinates)
            for light in first_row
        ]

    return coordinates


def find_transform(
    source_destinations: Iterable[tuple[tuple[int, int], tuple[int, int]]],
) -> tuple[int, int, int, int, int, int]:
    light_0, *lights = source_destinations
    (x0, y0), (x_0, y_0) = light_0

    # We are solving [[a, b, tx], [c, d, ty], [0, 0, 1]] * [xi, yi, 1] = [x_i, y_i, 1] for all i
    # We know that there is only flips and 90° rotations.
    for a, b, c, d in ((1, 0, 0, 1), (0, 1, 1, 0)):  # flip
        for _ in range(4):
            tx, ty = x_0 - (a * x0 + b * y0), y_0 - (c * x0 + d * y0)
            if all(a * xi + b * yi + tx == xi_ and c * xi + d * yi + ty == yi_ for (xi, yi), (xi_, yi_) in lights):
                return a, b, c, d, tx, ty
            a, b, c, d = -c, -d, a, b  # Rotate 90°
    raise RuntimeError("Transformation not found")


DEFAULT_ANCHORS = frozendict(
    {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
)


def part2(
    data: Data,
    anchors: dict[int, tuple[int, int]] = DEFAULT_ANCHORS,
    target: int = 2026,
) -> tuple[int, int]:
    coordinates = get_coordinates(data)

    for light, dest in anchors.items():
        print(light, coordinates[light], dest)

    a, b, c, d, tx, ty = find_transform(((coordinates[light], dest) for light, dest in anchors.items()))

    x, y = coordinates[target]
    return a * x + b * y + tx, c * x + d * y + ty
