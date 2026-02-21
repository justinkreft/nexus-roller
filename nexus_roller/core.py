"""
Core constants and data structures for nexus_roller.
"""

from dataclasses import dataclass
from typing import List


# Dice and Game Constants
THRESHOLD = 10                      # Default success threshold (sum >= this)
DIE_SIDES = 10                      # Standard d10 die (1-10)
DIE_FACE_COUNT = 10                 # Number of unique faces (for count arrays)

# Solver Configuration
DEFAULT_EXACT_TIMEOUT_SEC = 0.75    # Default timeout for exact solver
MAX_EXACT_DICE = 250                # Safety cap: exact solver expensive beyond this
TUI_SOLVER_TIMEOUT_SEC = 0.75       # Timeout for TUI dice rolls

# User Input Limits
MAX_USER_DICE = 10_000              # Maximum dice count user can input
MAX_THRESHOLD_VALUE = 100           # Maximum success threshold value
MIN_THRESHOLD_VALUE = 1             # Minimum success threshold value

# Display and UI
SUCCESS_METER_WIDTH = 22            # Width of success meter progress bar
MAX_HISTORY_ENTRIES = 100           # Maximum roll history entries in TUI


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
