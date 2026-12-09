from collections.abc import Generator

Data = Board = list[list[str]]


def parse(text: str) -> Data:
    return [list(line.strip()) for line in text.splitlines() if line.strip()]


TRACE_COSTS = frozendict(
    {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
)


def get_cost(board: Board) -> int:
    return sum(
        TRACE_COSTS[cell] * (1 + row + 1000 * col)
        for row, line in enumerate(board)
        for col, cell in enumerate(line)
        if cell in TRACE_COSTS
    )


DIRECTIONS = ((0, 1), (-1, 0), (0, -1), (1, 0))
RIGHT, UP, LEFT, DOWN = (1 << i for i in range(4))

TRACE_TO_NEIGHBORS = frozendict(
    {
        "|": UP | DOWN,
        "-": LEFT | RIGHT,
        "F": DOWN | RIGHT,
        "7": DOWN | LEFT,
        "L": UP | RIGHT,
        "J": UP | LEFT,
    }
)
NEIGHBORS_TO_TRACE = frozendict({n: c for c, n in TRACE_TO_NEIGHBORS.items()})
BROKEN_TRACE = "."
WALL = "#"


def gen_neighbors(board: Board, row: int, col: int) -> Generator[tuple[int, tuple[int, int], str]]:
    for i, (dr, dc) in enumerate(DIRECTIONS):
        row_, col_ = row + dr, col + dc
        if 0 <= row_ < len(board) and 0 <= col_ < len(board[row_]):
            cell = board[row_][col_]
        else:
            cell = WALL
        yield i, (row_, col_), cell


def get_min_max_neighbors(board: Board, row: int, col: int) -> tuple[int, int]:
    min_neighbors, max_neighbors = 0b0000, 0b1111
    for direction, _, cell in gen_neighbors(board, row, col):
        if cell == BROKEN_TRACE:
            continue
        neighbor_direction = (direction + 2) % 4
        if 1 << neighbor_direction & TRACE_TO_NEIGHBORS.get(cell, 0):
            min_neighbors |= 1 << direction
        else:
            max_neighbors &= 0b1111 ^ (1 << direction)

    return min_neighbors, max_neighbors


SetCells = dict[tuple[int, int], str]


def propagate(board: Board, to_visit: set[tuple[int, int]] | None = None) -> tuple[SetCells, bool]:
    if to_visit is None:
        to_visit = {
            (row, col) for row, line in enumerate(board) for col, cell in enumerate(line) if cell == BROKEN_TRACE
        }

    set_cells = {}
    while to_visit:
        row, col = to_visit.pop()
        min_neighbors, max_neighbors = get_min_max_neighbors(board, row, col)
        if not (min_neighbors.bit_count() <= 2 <= max_neighbors.bit_count()):
            return set_cells, False

        found_neighbors = None
        if max_neighbors.bit_count() == 2:
            found_neighbors = max_neighbors
        elif min_neighbors.bit_count() == 2:
            found_neighbors = min_neighbors
        if found_neighbors is not None:
            board[row][col] = NEIGHBORS_TO_TRACE[found_neighbors]
            set_cells[(row, col)] = NEIGHBORS_TO_TRACE[found_neighbors]
            for _, pos, cell in gen_neighbors(board, row, col):
                if cell == BROKEN_TRACE:
                    to_visit.add(pos)

    return set_cells, True


def show_board(board: Board):
    print("\n".join("".join(line) for line in board))


def part1(data: Data) -> int:
    board = [[cell for cell in line] for line in data]
    propagate(board)
    # show_board(board)
    return get_cost(board)


NEXT_DIRECTION = {
    from_direction: {
        NEIGHBORS_TO_TRACE[1 << from_direction | 1 << to_direction]: to_direction
        for to_direction in range(4)
        if to_direction != from_direction
    }
    for from_direction in range(4)
}


def check_loop(board: Board, row: int, col: int) -> int | None:
    from_direction = next(i for i in range(4) if (1 << i) & TRACE_TO_NEIGHBORS[board[row][col]])
    r, c = row, col
    length = 0
    while (cell := board[r][c]) != BROKEN_TRACE:
        if length > 0 and r == row and c == col:
            return length
        direction = NEXT_DIRECTION[from_direction][cell]
        dr, dc = DIRECTIONS[direction]
        r += dr
        c += dc
        from_direction = (direction + 2) % 4
        length += 1
    return None


def check(board: Board, trace, row: int, col: int) -> tuple[SetCells, bool, int | None]:
    board[row][col] = trace
    to_visit = {(r, c) for _, (r, c), cell in gen_neighbors(board, row, col) if cell == BROKEN_TRACE}
    set_cells, success = propagate(board, to_visit)
    set_cells[(row, col)] = trace
    loop = check_loop(board, row, col) if success else 0
    for r, c in set_cells:
        board[r][c] = BROKEN_TRACE
    return set_cells, success, loop


def solve(board: Board):
    propagate(board)

    total_length = sum(cell != WALL for line in board for cell in line)
    to_visit = [(row, col) for row, line in enumerate(board) for col, cell in enumerate(line) if cell == BROKEN_TRACE]

    while to_visit:
        next_to_visit = []
        for row, col in to_visit:
            if board[row][col] != BROKEN_TRACE:
                continue

            min_neighbors, max_neighbors = get_min_max_neighbors(board, row, col)
            assert min_neighbors.bit_count() <= 2 <= max_neighbors.bit_count()

            candidates = {}
            for candidate, trace in NEIGHBORS_TO_TRACE.items():
                if (min_neighbors & ~candidate) or (candidate & ~max_neighbors):
                    continue
                set_cells, success, loop = check(board, trace, row, col)
                if success and (loop is None or loop == total_length):
                    candidates[candidate] = set_cells

            assert board[row][col] == BROKEN_TRACE

            assert len(candidates) >= 1
            if len(candidates) > 1:
                next_to_visit.append((row, col))
                continue

            set_cells = next(iter(candidates.values()))
            for (r, c), trace in set_cells.items():
                board[r][c] = trace
        if next_to_visit == to_visit:
            raise ValueError("Lookahead stuck: Needs backtracking.")
        to_visit = next_to_visit


def part2(data: Data) -> int:
    board = [[cell for cell in line] for line in data]
    solve(board)
    # show_board(board)
    return get_cost(board)
