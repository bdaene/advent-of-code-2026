import re
from abc import ABC, abstractmethod
from collections import defaultdict
from random import random

Location = tuple[int, int] | tuple[float, float]
Locations = dict[str, Location]


class Instruction(ABC):
    pattern: str

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def resolve(self, instructions: Instructions) -> Location: ...

    @abstractmethod
    def try_resolve(self, locations: Locations) -> bool: ...

    @abstractmethod
    def simulate(self, locations: Locations) -> None: ...

    @abstractmethod
    def get_error(self, locations: Locations) -> float: ...

    @abstractmethod
    def get_names(self) -> list[str]: ...

    @abstractmethod
    def to_row(self, m: int, names_to_idx: dict[str, int]) -> list[int]: ...


Data = list[Instruction]


class InstructionAt(Instruction):
    pattern = re.compile(r"(\w+) is at (\d+),(\d+)")

    def __init__(self, name: str, x: int, y: int):
        super().__init__(name=name)
        self.x = x
        self.y = y

    def resolve(self, instructions: Instructions) -> Location:
        return self.x, self.y

    def try_resolve(self, locations: Locations) -> bool:
        locations[self.name] = self.x, self.y
        return True

    def simulate(self, locations: Locations):
        locations[self.name] = (self.x, self.y)

    def get_error(self, locations: Locations) -> float:
        x, y = locations[self.name]
        return (x - self.x) ** 2 + (y - self.y) ** 2

    def get_names(self) -> list[str]:
        return [self.name]

    def to_row(self, m: int, names_to_idx: dict[str, int]) -> list[int]:
        row = [0] * m
        i = names_to_idx[self.name]
        row[i], row[-2], row[-1] = 1, self.x, self.y
        return row


class InstructionFrom(Instruction):
    pattern = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")

    def __init__(self, name: str, dx: int, dy: int, reference: str):
        super().__init__(name=name)
        self.reference = reference
        self.dx = dx
        self.dy = dy

    def resolve(self, instructions: Instructions) -> Location:
        x, y = instructions.resolve(self.reference)
        return x + self.dx, y + self.dy

    def try_resolve(self, locations: Locations) -> bool:
        if self.reference in locations:
            rx, ry = locations[self.reference]
            locations[self.name] = rx + self.dx, ry + self.dy
            return True
        elif self.name in locations:
            x, y = locations[self.name]
            locations[self.reference] = x - self.dx, y - self.dy
            return True
        else:
            return False

    def simulate(self, locations: Locations):
        x, y = locations[self.name]
        rx, ry = locations[self.reference]
        mx, my = x + rx, y + ry
        locations[self.name] = ((mx + self.dx) / 2, (my + self.dy) / 2)
        locations[self.reference] = ((mx - self.dx) / 2, (my - self.dy) / 2)

    def get_error(self, locations: Locations) -> float:
        x, y = locations[self.name]
        rx, ry = locations[self.reference]
        return (x - (rx + self.dx)) ** 2 + (y - (ry + self.dy)) ** 2

    def get_names(self) -> list[str]:
        return [self.name, self.reference]

    def to_row(self, m: int, names_to_idx: dict[str, int]) -> list[int]:
        row = [0] * m
        i, r = names_to_idx[self.name], names_to_idx[self.reference]
        row[i], row[r], row[-2], row[-1] = 1, -1, self.dx, self.dy
        return row


class InstructionBetween(Instruction):
    pattern = re.compile(r"(\w+) is between (\w+) and (\w+)")

    def __init__(self, name: str, ref_a: str, ref_b: str):
        super().__init__(name=name)
        self.ref_a = ref_a
        self.ref_b = ref_b

    def resolve(self, instructions: Instructions) -> Location:
        xa, ya = instructions.resolve(self.ref_a)
        xb, yb = instructions.resolve(self.ref_b)
        return (xa + xb) // 2, (ya + yb) // 2

    def try_resolve(self, locations: Locations) -> bool:
        if self.ref_a in locations and self.ref_b in locations:
            (rax, ray), (rbx, rby) = locations[self.ref_a], locations[self.ref_b]
            locations[self.name] = (rax + rbx) // 2, (ray + rby) // 2
            return True
        elif self.ref_a in locations and self.name in locations:
            (rx, ry), (x, y) = locations[self.ref_a], locations[self.name]
            locations[self.ref_b] = 2 * x - rx, 2 * y - ry
            return True
        elif self.ref_b in locations and self.name in locations:
            (rx, ry), (x, y) = locations[self.ref_b], locations[self.name]
            locations[self.ref_a] = 2 * x - rx, 2 * y - ry
            return True
        else:
            return False

    def simulate(self, locations: Locations):
        x, y = locations[self.name]
        xa, ya = locations[self.ref_a]
        xb, yb = locations[self.ref_b]
        mx, my = (xa + xb + x) / 3, (ya + yb + y) / 3
        dx, dy = mx - (xa + xb) / 2, my - (ya + yb) / 2

        locations[self.name] = (mx, my)
        locations[self.ref_a] = (xa + dx, ya + dy)
        locations[self.ref_b] = (xb + dx, yb + dy)

    def get_error(self, locations: Locations) -> float:
        x, y = locations[self.name]
        xa, ya = locations[self.ref_a]
        xb, yb = locations[self.ref_b]
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        return (x - mx) ** 2 + (y - my) ** 2

    def get_names(self) -> list[str]:
        return [self.name, self.ref_a, self.ref_b]

    def to_row(self, m: int, names_to_idx: dict[str, int]) -> list[int]:
        row = [0] * m
        p, a, b = names_to_idx[self.name], names_to_idx[self.ref_a], names_to_idx[self.ref_b]
        row[p], row[a], row[b] = 2, -1, -1
        return row


class UndefinedError(Exception): ...


class Instructions:
    def __init__(self, instructions: Data):
        self.instructions = defaultdict(list)
        for instruction in instructions:
            self.instructions[instruction.name].append(instruction)
        self.known_locations: dict[str, Location] = {}
        self.visited_instructions: dict[int, Instruction] = {}

    def resolve(self, name: str) -> Location:
        if name in self.known_locations:
            return self.known_locations[name]
        for instruction in self.instructions[name]:
            if id(instruction) in self.visited_instructions:
                continue
            self.visited_instructions[id(instruction)] = instruction
            try:
                location = instruction.resolve(self)
            except UndefinedError:
                continue
            self.known_locations[name] = location
            return location
        raise UndefinedError()


def parse(text: str) -> Data:
    instructions = []
    for line in text.strip().splitlines():
        if m := InstructionAt.pattern.match(line):
            name, x, y = m.groups()
            instruction = InstructionAt(name, int(x), int(y))
        elif m := InstructionFrom.pattern.match(line):
            name, dx, dy, reference = m.groups()
            instruction = InstructionFrom(name, int(dx), int(dy), reference)
        elif m := InstructionBetween.pattern.match(line):
            name, *references = m.groups()
            instruction = InstructionBetween(name, *references)
        else:
            raise ValueError(f"Invalid instruction: {line}")

        instructions.append(instruction)

    return instructions


def part1(data: Data) -> Location:
    instructions = Instructions(data)
    return instructions.resolve("SHOVEL")


def simulate(data: Data) -> Locations:
    locations: dict[str, Location] = defaultdict(lambda: (random() * 20000, random() * 20000))

    between_instructions = [instruction for instruction in data if isinstance(instruction, InstructionBetween)]
    other_instructions = [instruction for instruction in data if not isinstance(instruction, InstructionBetween)]

    while True:
        error = sum(instruction.get_error(locations) for instruction in data)
        if error < 0.001:
            return locations
        x, y = locations["X"]
        print(f"X is at {round(x)},{round(y)} ({x:.3f},{y:.3f}). Error: {error:.3f}")
        for instruction in between_instructions:
            instruction.simulate(locations)
        for _ in range(1):
            for instruction in other_instructions:
                instruction.simulate(locations)


def part2_simulator(data: Data) -> Location:
    locations = simulate(data)
    return locations["X"]


def prune(instructions: Data, locations: Locations) -> tuple[Data, Data]:
    solved_instructions, unsolved_instructions = [], []
    for instruction in instructions:
        if instruction.try_resolve(locations):
            solved_instructions.append(instruction)
        else:
            unsolved_instructions.append(instruction)
    return solved_instructions, unsolved_instructions


EPS = 10**-9


def solve(instructions: Data, locations: Locations):
    names: set[str] = set()
    for instruction in instructions:
        names.update(instruction.get_names())
    sorted_names = sorted(names)
    names_to_idx = {name: i for i, name in enumerate(sorted_names)}

    # Construct the constraint matrix Ap | B
    n, m = len(instructions), len(names)
    rows = [instruction.to_row(m + 2, names_to_idx) for instruction in instructions]

    # Compress
    known_idx = {j: locations[name] for j in range(m) if (name := sorted_names[j]) in locations}
    for row in rows:
        x, y = row[-2:]
        for j, (dx, dy) in reversed(known_idx.items()):
            a = row.pop(j)
            x -= a * dx
            y -= a * dy
        row[-2:] = [x, y]
    compressed_names = [sorted_names[j] for j in range(m) if j not in known_idx]

    m, skipped_names = len(compressed_names), 0
    for j, name in enumerate(compressed_names):
        r = max((i for i in range(j - skipped_names, n)), key=lambda i: abs(rows[i][j]))
        pivot_row = rows[r]
        p = pivot_row[j]
        if abs(p) < EPS:
            print(f"Skipped: {name}")
            skipped_names += 1
            continue
        # print(j, r, p)
        rows[j - skipped_names], rows[r] = rows[r], rows[j - skipped_names]
        for k in range(j, m + 2):
            pivot_row[k] /= p
        for i in range(n):
            if i == j - skipped_names:
                continue
            row = rows[i]
            a = row[j]
            for k in range(j, m + 2):
                row[k] -= pivot_row[k] * a

    skipped_names = 0
    for j, name in enumerate(compressed_names):
        if abs(rows[j - skipped_names][j]) < EPS:
            skipped_names += 1
            continue
        row = rows[j - skipped_names]
        if any(k != j and row[k] != 0 for k in range(m)):
            print(f"Floating: {name} ({[compressed_names[k] for k in range(m) if abs(row[k]) >= EPS]})")
            continue
        a, x, y = row[j], row[-2], row[-1]
        locations[name] = x / a, y / a


def part2_solver(data: Data) -> Location:

    locations = {}
    unsolved_instructions = data
    while True:
        solved_instructions, unsolved_instructions = prune(unsolved_instructions, locations)
        if not solved_instructions:
            break

    solve(unsolved_instructions, locations)
    x, y = locations["X"]
    assert (x - round(x)) ** 2 + (y - round(y)) ** 2 < EPS
    return round(x), round(y)


def part2(data: Data, use_solver: bool = True):
    if use_solver:
        return part2_solver(data)
    else:
        return part2_simulator(data)
