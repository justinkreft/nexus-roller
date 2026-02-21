"""
Helper functions for exact solver (count conversion, candidate generation).
"""

from functools import lru_cache
from typing import List, Tuple

from .core import THRESHOLD, DIE_FACE_COUNT


def _to_counts(dice: List[int]) -> Tuple[int, ...]:
    """Convert dice list to count tuple representation."""
    counts = [0] * DIE_FACE_COUNT  # idx 0->face1 ... 9->face10
    for d in dice:
        counts[d - 1] += 1
    return tuple(counts)


def _counts_to_list_desc(counts: Tuple[int, ...]) -> List[int]:
    """Convert count tuple back to sorted dice list (descending)."""
    out: List[int] = []
    for face in range(10, 0, -1):
        out.extend([face] * counts[face - 1])
    return out


def _subtract_counts(a: Tuple[int, ...], b: Tuple[int, ...]) -> Tuple[int, ...]:
    """Subtract count tuple b from a."""
    return tuple(a[i] - b[i] for i in range(10))


def _can_apply(state: Tuple[int, ...], use: Tuple[int, ...]) -> bool:
    """Check if we can subtract 'use' from 'state' (all counts remain non-negative)."""
    return all(use[i] <= state[i] for i in range(10))


def _sum_counts(state: Tuple[int, ...]) -> int:
    """Calculate total pip value from count tuple."""
    return sum((i + 1) * state[i] for i in range(10))


@lru_cache(maxsize=16)
def _generate_candidate_groups(threshold: int = THRESHOLD) -> Tuple[Tuple[int, ...], ...]:
    """
    Generate all valid success group patterns for exact solver.

    A group is a multiset count tuple where counts[i] = number of dice with value (i+1).
    Example: (0,0,0,0,1,0,0,0,0,2) represents one 5 and two 10s.

    Constraints:
    - threshold <= sum(group) <= (2*threshold - 1)

    Why upper bound is (2*threshold - 1):
    - If a group has sum >= 2*threshold, it contains enough pips for TWO successes
    - Better to split it into two separate successes (more successes = better)
    - Therefore, no optimal solution uses groups with sum >= 2*threshold

    Mathematical proof:
    - Group A: sum = 2k where k >= threshold
    - Split into B + C where sum(B) = sum(C) = k
    - Both B and C are valid successes (sum >= threshold)
    - 2 successes > 1 success, so splitting is always better

    The candidates are sorted by (sum, dice_count) to help pruning in exact solver.
    Cached via @lru_cache since same threshold is used across many solver calls.

    Args:
        threshold: Minimum sum for valid success (default: 10)

    Returns:
        Tuple of count tuples representing all valid group patterns

    Examples:
        >>> candidates = _generate_candidate_groups(threshold=10)
        >>> # Contains (0,0,0,0,0,0,0,0,0,1) = single 10
        >>> # Contains (0,0,0,0,0,0,0,0,1,0) = single 9 (invalid, sum=9)
        >>> # Contains (1,0,0,0,0,0,0,0,0,1) = one 1 + one 10 (sum=11, valid)
    """
    results: List[Tuple[int, ...]] = []
    curr = [0] * DIE_FACE_COUNT
    max_sum = 2 * threshold - 1

    def rec(face: int, running_sum: int):
        if running_sum >= threshold:
            results.append(tuple(curr))
        if running_sum >= max_sum or face > 10:
            return

        val = face
        max_k = (max_sum - running_sum) // val
        orig = curr[face - 1]
        for k in range(0, max_k + 1):
            curr[face - 1] = orig + k
            rec(face + 1, running_sum + k * val)
        curr[face - 1] = orig

    rec(1, 0)
    results = [g for g in results if any(g)]
    # Order: tighter sums first, then fewer dice (helps pruning)
    results.sort(key=lambda g: (_sum_counts(g), sum(g)))
    return tuple(results)  # Return tuple for hashability
