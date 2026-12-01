"""Advent of Code 2026 solutions.

Each day module ``dayNN`` defines:
  - ``parse(text: str) -> Data``: shared input parser,
  - ``parse_partN(text: str) -> Data`` (optional): parser override for part N,
  - ``part1(data)``, ``part2(data)``: solvers.

Parts sharing logic simply alias or call each other (``part2 = part1``).
"""

from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from types import ModuleType
from typing import Any

DATA_DIR = Path(__file__).parent.parent / "data"
DAYS = range(1, 13)
PARTS = (1, 2)


def load_day(day: int) -> ModuleType:
    return import_module(f"{__name__}.day{day:02d}")


def input_path(day: int) -> Path:
    return DATA_DIR / f"day{day:02d}.txt"


def get_solver(module: ModuleType, part: int) -> tuple[Callable[[str], Any], Callable[..., Any]]:
    solver = getattr(module, f"part{part}", None)
    if solver is None:
        raise NotImplementedError(f"{module.__name__} has no part{part}")
    parser = getattr(module, f"parse_part{part}", None) or module.parse
    return parser, solver


def solve(day: int, part: int, text: str, **kwargs: Any) -> Any:
    parser, solver = get_solver(load_day(day), part)
    return solver(parser(text), **kwargs)
