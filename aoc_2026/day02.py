from collections import Counter

Data = str


def parse(text: str) -> Data:
    return text.strip()


WAYPOINTS = "roygbv"
NB_WAYPOINTS = len(WAYPOINTS)


def part1(data: Data) -> int:
    offset = 0
    total = 0
    for c in data:
        waypoint = WAYPOINTS.index(c)
        total += (waypoint - offset) % NB_WAYPOINTS or NB_WAYPOINTS
        offset = waypoint
    return total


def part2(data: Data) -> int:
    count = Counter(data)
    total = NB_WAYPOINTS * count.pop(WAYPOINTS[0], 0)
    offset = NB_WAYPOINTS
    for waypoint in reversed(range(1, NB_WAYPOINTS)):
        waypoint_count = count.pop(WAYPOINTS[waypoint], 0)
        if waypoint_count > 0:
            total += NB_WAYPOINTS * waypoint_count - (offset - waypoint)
            offset = waypoint
    return total
