"""
Success maximization solvers (heuristic, exact, repair).
"""

from functools import lru_cache
from typing import List, Optional, Tuple
import time

from .core import THRESHOLD, MAX_EXACT_DICE
from .helpers import (
    _to_counts,
    _counts_to_list_desc,
    _subtract_counts,
    _can_apply,
    _sum_counts,
    _generate_candidate_groups,
)


def maximize_successes_heuristic(dice_sorted_desc: List[int], threshold: int = THRESHOLD) -> Tuple[List[List[int]], List[int]]:
    """
    Greedy heuristic for maximizing success count.

    Algorithm (three-phase):
    1. Auto-successes: Extract all dice >= threshold (single-die successes)
    2. Greedy pairing: Pair smallest + largest from remaining dice
       - If sum >= threshold, create 2-die success
       - Otherwise, smallest becomes leftover
    3. Greedy grouping: Build multi-die successes from leftovers
       - Anchor on largest remaining die
       - Greedily add smallest dice until sum >= threshold
       - Stop when no more successes possible

    This heuristic is NOT optimal but runs in O(n log n) time.
    It may miss opportunities where different groupings yield more successes.

    Args:
        dice_sorted_desc: Dice values in descending order
        threshold: Minimum sum for a valid success group (default: 10)

    Returns:
        (successes, remainders) where:
        - successes: List of success groups (each group sums >= threshold)
        - remainders: Dice that couldn't form any more successes

    Examples:
        >>> maximize_successes_heuristic([10, 9, 1], threshold=10)
        ([[10], [9, 1]], [])

        >>> maximize_successes_heuristic([5, 4, 3], threshold=10)
        ([], [5, 4, 3])  # No valid success possible

        >>> maximize_successes_heuristic([10], threshold=50)
        ([], [10])  # 10 < 50, goes to remainders
    """
    if not dice_sorted_desc:
        return [], []

    dice = list(dice_sorted_desc)
    successes: List[List[int]] = []

    auto_successes: List[int] = []
    others: List[int] = []
    for d in dice:
        if d >= threshold:
            auto_successes.append(d)
        else:
            others.append(d)
    for die in auto_successes:
        successes.append([die])

    others.sort()
    i, j = 0, len(others) - 1
    leftovers: List[int] = []
    while i < j:
        if others[i] + others[j] >= threshold:
            successes.append([others[j], others[i]])
            i += 1
            j -= 1
        else:
            leftovers.append(others[i])
            i += 1
    if i == j:
        leftovers.append(others[i])

    leftovers.sort()
    l, r = 0, len(leftovers) - 1
    remainders: List[int] = []

    while l <= r:
        anchor = leftovers[r]
        r -= 1
        group = [anchor]
        s = anchor
        while l <= r and s < threshold:
            group.append(leftovers[l])
            s += leftovers[l]
            l += 1
        if s >= threshold:
            group.sort(reverse=True)
            successes.append(group)
        else:
            # Failed to form success - add all dice from failed group to remainders
            remainders.extend(group)
            if l <= r:
                remainders.extend(leftovers[l : r + 1])
            break

    successes.sort(key=lambda g: (len(g), sum(g), g), reverse=True)
    remainders.sort(reverse=True)
    return successes, remainders


def maximize_successes_repair(
    initial_successes: List[List[int]],
    initial_remainders: List[int],
    threshold: int = THRESHOLD
) -> Tuple[List[List[int]], List[int]]:
    """
    Local optimization pass to improve near-optimal solutions.

    Strategy (two-phase):
    1. Extraction phase:
       - For each success group with 2+ dice, try extracting smallest die
       - Only extract if group remains valid (sum >= threshold) without it
       - Add all extracted dice to remainder pool

    2. Rebuild phase:
       - Run heuristic algorithm on enlarged remainder pool
       - Try to form new successes from extracted dice + original remainders

    3. Accept if improved:
       - Only keep new solution if success count increases
       - Otherwise return original solution unchanged

    This is a local optimization that can escape some heuristic local maxima
    but does NOT guarantee global optimality. Useful as middle ground between
    fast heuristic and expensive exact solver.

    Complexity: O(n log n) - same as heuristic, just run twice

    Args:
        initial_successes: Success groups from heuristic/exact solver
        initial_remainders: Dice that couldn't form successes
        threshold: Minimum sum for valid success (default: 10)

    Returns:
        (successes, remainders) - Improved solution or original if no improvement

    Examples:
        >>> # Heuristic found suboptimal grouping
        >>> initial_successes = [[8, 2], [7, 3]]  # 2 successes
        >>> initial_remainders = [5, 5]
        >>> maximize_successes_repair(initial_successes, initial_remainders, threshold=10)
        ([[8, 2], [7, 3], [5, 5]], [])  # 3 successes - improved!

        >>> # Already optimal, can't improve
        >>> maximize_successes_repair([[10], [10]], [], threshold=10)
        ([[10], [10]], [])  # No change
    """
    if not initial_remainders:
        # Nothing in remainder pool, can't improve
        return initial_successes, initial_remainders

    successes = [list(g) for g in initial_successes]  # deep copy
    remainders = list(initial_remainders)

    # Try to extract dice from successes
    extracted: List[int] = []
    for group in successes:
        if len(group) <= 1:
            continue  # Can't extract from single-die group
        group_sorted = sorted(group)
        smallest = group_sorted[0]
        remaining_sum = sum(group) - smallest

        if remaining_sum >= threshold:
            # Can safely extract this die
            group.remove(smallest)
            extracted.append(smallest)

    # Add extracted dice to remainder pool
    remainders.extend(extracted)
    remainders.sort(reverse=True)

    # Try to build new successes from enlarged remainder pool
    # Use greedy pairing like heuristic
    remainders.sort()
    i, j = 0, len(remainders) - 1
    new_successes: List[List[int]] = []
    leftovers: List[int] = []

    while i < j:
        if remainders[i] + remainders[j] >= threshold:
            new_successes.append([remainders[j], remainders[i]])
            i += 1
            j -= 1
        else:
            leftovers.append(remainders[i])
            i += 1
    if i == j:
        leftovers.append(remainders[i])

    # Try greedy grouping on leftovers
    leftovers.sort()
    l, r = 0, len(leftovers) - 1
    final_remainders: List[int] = []

    while l <= r:
        anchor = leftovers[r]
        r -= 1
        group = [anchor]
        s = anchor
        while l <= r and s < threshold:
            group.append(leftovers[l])
            s += leftovers[l]
            l += 1
        if s >= threshold:
            group.sort(reverse=True)
            new_successes.append(group)
        else:
            final_remainders.append(anchor)
            if l <= r:
                final_remainders.extend(leftovers[l : r + 1])
            break

    # Combine original (modified) successes with new successes
    all_successes = successes + new_successes
    all_successes.sort(key=lambda g: (len(g), sum(g), g), reverse=True)
    final_remainders.sort(reverse=True)

    # Only accept if we improved success count
    if len(all_successes) > len(initial_successes):
        return all_successes, final_remainders
    else:
        return initial_successes, initial_remainders


def maximize_successes_exact(
    dice_sorted_desc: List[int],
    *,
    timeout_sec: float,
    threshold: int = THRESHOLD,
) -> Tuple[List[List[int]], List[int]]:
    """
    Find the provably optimal maximum number of successes using branch-and-bound.

    Algorithm:
    1. Convert dice to count tuple representation (multiset)
       - Reduces state space: [10,10,5,5] and [5,10,5,10] are identical
       - Enables memoization across equivalent states

    2. Generate candidate success groups (threshold <= sum <= 2*threshold-1)
       - Upper bound (2*threshold-1) is optimal: using >= 2*threshold pips
         for one success wastes opportunity for two successes
       - Cached across all invocations for same threshold

    3. Recursive search with pruning:
       - For each state, try all valid candidate groups
       - Recursively solve remaining dice
       - Track best solution found
       - Prune branches that can't beat current best:
         if (1 + remaining_upper_bound) <= best: skip branch
       - Memoize all states for instant lookup on revisit

    4. Timeout protection:
       - Check elapsed time on every recursive call
       - Raise TimeoutError if exceeded
       - Caller should fallback to heuristic

    Complexity: Exponential worst-case, but pruning + memoization make it
    practical for pools up to ~250 dice. Timeout ensures bounded runtime.

    Args:
        dice_sorted_desc: Dice values in descending order
        timeout_sec: Maximum runtime before raising TimeoutError
        threshold: Minimum sum for valid success (default: 10)

    Returns:
        (successes, remainders) - Provably optimal grouping

    Raises:
        TimeoutError: If timeout_sec exceeded during search

    Examples:
        >>> maximize_successes_exact([10, 9, 1], timeout_sec=1.0)
        ([[10], [9, 1]], [])  # Optimal: 2 successes

        >>> maximize_successes_exact([5] * 100, timeout_sec=0.001)
        TimeoutError  # Too complex, times out
    """
    initial = _to_counts(dice_sorted_desc)
    start = time.monotonic()
    candidate_groups = _generate_candidate_groups(threshold)

    @lru_cache(maxsize=None)
    def solve(state: Tuple[int, ...]) -> Tuple[int, Optional[Tuple[int, ...]]]:
        if (time.monotonic() - start) > timeout_sec:
            raise TimeoutError

        total = _sum_counts(state)
        if total < threshold:
            return 0, None

        ub = total // threshold
        if ub == 0:
            return 0, None

        best = 0
        best_group: Optional[Tuple[int, ...]] = None

        for group in candidate_groups:
            if not _can_apply(state, group):
                continue

            next_state = _subtract_counts(state, group)
            next_sum = _sum_counts(next_state)

            # bound prune
            if 1 + (next_sum // threshold) <= best:
                continue

            sub_best, _ = solve(next_state)
            score = 1 + sub_best
            if score > best:
                best = score
                best_group = group
                if best == ub:
                    break

        return best, best_group

    groups: List[List[int]] = []
    state = initial
    while True:
        best_score, group = solve(state)
        if group is None or best_score == 0:
            break
        groups.append(_counts_to_list_desc(group))
        state = _subtract_counts(state, group)

    remainders = _counts_to_list_desc(state)
    groups.sort(key=lambda g: (len(g), sum(g), g), reverse=True)
    return groups, remainders


def maximize_successes(
    dice_sorted_desc: List[int],
    *,
    timeout_sec: float,
    mode: str = "exact",
    threshold: int = THRESHOLD,
) -> Tuple[List[List[int]], List[int], bool, bool]:
    """
    Returns (successes, remainders, used_exact_solver, timed_out)

    Modes:
    - fast: heuristic only
    - smart: heuristic + repair pass
    - exact: exact solver with timeout fallback (default)
    - strict: exact solver only, no fallback
    """
    if mode == "fast":
        s, r = maximize_successes_heuristic(dice_sorted_desc, threshold=threshold)
        return s, r, False, False

    elif mode == "smart":
        s, r = maximize_successes_heuristic(dice_sorted_desc, threshold=threshold)
        s, r = maximize_successes_repair(s, r, threshold=threshold)
        return s, r, False, False

    elif mode == "strict":
        # Exact only, no timeout fallback
        s, r = maximize_successes_exact(dice_sorted_desc, timeout_sec=timeout_sec, threshold=threshold)
        return s, r, True, False

    else:  # mode == "exact" (default)
        if len(dice_sorted_desc) > MAX_EXACT_DICE:
            s, r = maximize_successes_heuristic(dice_sorted_desc, threshold=threshold)
            return s, r, False, False

        try:
            s, r = maximize_successes_exact(dice_sorted_desc, timeout_sec=timeout_sec, threshold=threshold)
            return s, r, True, False
        except TimeoutError:
            s, r = maximize_successes_heuristic(dice_sorted_desc, threshold=threshold)
            return s, r, False, True
