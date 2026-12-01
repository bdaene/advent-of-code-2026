import argparse
from pathlib import Path
from time import perf_counter_ns

from aoc_2026 import DAYS, PARTS, get_solver, input_path, load_day


def run(day: int, part: int, path: Path) -> None:
    parser, solver = get_solver(load_day(day), part)

    start = perf_counter_ns()
    data = parser(path.read_text())
    print(f"Parsing time: {(perf_counter_ns() - start) / 10**6:.3f} ms")

    start = perf_counter_ns()
    result = solver(data)
    print(f"Solving time: {(perf_counter_ns() - start) / 10**6:.3f} ms")
    print(f"Result: {result}")


def main() -> None:
    arg_parser = argparse.ArgumentParser(description="Run an Advent of Code 2026 day.")
    arg_parser.add_argument("day", type=int, choices=DAYS)
    arg_parser.add_argument("part", type=int, nargs="?", choices=PARTS, help="default: all implemented parts")
    arg_parser.add_argument("-i", "--input", type=Path, help="input file (default: data/dayNN.txt)")
    args = arg_parser.parse_args()

    path = args.input or input_path(args.day)
    if not path.exists():
        arg_parser.error(f"input file not found: {path}")

    module = load_day(args.day)
    parts = [args.part] if args.part else [part for part in PARTS if hasattr(module, f"part{part}")]
    for part in parts:
        print(f"--- Day {args.day} part {part}")
        run(args.day, part, path)


if __name__ == "__main__":
    main()
