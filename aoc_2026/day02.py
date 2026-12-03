Data = str


def parse(text: str) -> Data:
    return text.strip()


WAYPOINTS = "roygbv"
NB_WAYPOINTS = len(WAYPOINTS)


def part1(data: Data) -> int:
    # Let o[i] be the offset of data[i] in WAYPOINTS (starting from offset 0).
    # Moving from data[i] to data[i+1] we travel o[i+1] - o[i] + (NB_WAYPOINTS if we wrap around).
    # o[n-1] - o[n-2] + o[n-2] - o[n-3] + ... + o[1] - o[0] + o[0] - 0 cancels out to o[n-1] - 0 = o[n-1].
    # So we finally have o[n-1] + NB_WAYPOINTS * #wraps.
    waypoint_offsets = {waypoint: offset for offset, waypoint in enumerate(WAYPOINTS)}
    offset, wraps = 0, 0
    for waypoint in data:
        new_offset = waypoint_offsets[waypoint]
        wraps += new_offset <= offset
        offset = new_offset
    return wraps * NB_WAYPOINTS + offset


def part2(data: Data) -> int:
    # To maximize o[n-1] + NB_WAYPOINTS * #wraps, we have to maximize #wraps.
    # A step wraps when o[i+1] <= o[i], so #wraps is at most len(data).
    # We loose 1 wrap if we need to leave the offset 0 waypoint.
    # This is reached by putting all offset-0 waypoints first, then the others in descending order:
    # So we finally have o[n-1] + NB_WAYPOINTS * (len(data) (-1 if not all offset 0))
    for offset in range(1, NB_WAYPOINTS):
        if WAYPOINTS[offset] in data:
            wraps = len(data) - 1
            break
    else:
        offset, wraps = 0, len(data)
    return wraps * NB_WAYPOINTS + offset
