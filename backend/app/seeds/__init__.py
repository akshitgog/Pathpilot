"""Database seed package for PathPilot."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.seeds.seed_runner import run_seeds

__all__ = ["run_seeds"]


def __getattr__(name: str):
    if name == "run_seeds":
        from app.seeds.seed_runner import run_seeds

        return run_seeds
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

