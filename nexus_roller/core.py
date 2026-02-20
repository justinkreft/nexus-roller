"""
Core constants and data structures for nexus_roller.
"""

from dataclasses import dataclass
from typing import List


# Constants
THRESHOLD = 10
DIE_SIDES = 10

# Safety cap: exact solver can still be expensive on huge pools even with timeout.
MAX_EXACT_DICE = 250
DEFAULT_EXACT_TIMEOUT_SEC = 0.75


@dataclass(frozen=True)
class Result:
    """Result of a dice roll optimization."""
    dice_final_sorted: List[int]
    successes: List[List[int]]
    remainders: List[int]
    exploded: bool
    explosion_rolls: List[int]
    total_sum: int
    max_success_bound: int
    remainder_count: int
    verified_optimal: bool     # True if exact solver finished OR boundary reached
    used_exact_solver: bool    # True if exact solver finished; False if heuristic used (including timeout)
    timed_out: bool            # True if exact solver timed out and we fell back
    mode: str                  # Solver mode used: fast, smart, exact, strict
    overfill: int              # Total wasted pips (sum of all successes - threshold * success count)
    threshold: int             # Success threshold used


@dataclass
class Telemetry:
    """Track solver usage statistics during simulation."""
    exact_solver_count: int = 0
    timeout_count: int = 0
    repair_count: int = 0
