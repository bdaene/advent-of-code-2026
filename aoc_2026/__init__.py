"""Advent of Code 2026 solutions.

Each day module ``dayNN`` defines:
  - ``parse(text: str) -> Data``: input parser, run once and shared by both parts,
  - ``part1(data)``, ``part2(data)``: solvers; they must not mutate ``data``.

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


def get_solver(module: ModuleType, part: int) -> Callable[..., Any]:
    solver = getattr(module, f"part{part}", None)
    if solver is None:
        raise NotImplementedError(f"{module.__name__} has no part{part}")
    return solver


def solve(day: int, part: int, text: str, **kwargs: Any) -> Any:
    module = load_day(day)
    return get_solver(module, part)(module.parse(text), **kwargs)
