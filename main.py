import argparse
from pathlib import Path
from time import perf_counter_ns

from aoc_2026 import DAYS, PARTS, get_solver, input_path, load_day


def elapsed_ms(start: int) -> str:
    return f"{(perf_counter_ns() - start) / 10**6:.3f} ms"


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
    solvers = {part: get_solver(module, part) for part in parts}

    print(f"--- Day {args.day}")
    text = path.read_text()
    start = perf_counter_ns()
    data = module.parse(text)
    print(f"Parsing time: {elapsed_ms(start)}")

    for part, solver in solvers.items():
        print(f"--- part {part}")
        start = perf_counter_ns()
        result = solver(data)
        print(f"Solving time: {elapsed_ms(start)}")
        print(f"Result: {result}")


if __name__ == "__main__":
    main()
