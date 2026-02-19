#!/usr/bin/env python3
"""
nexus_roller.py — locked version + solver timeout + CLI arg for dice count

Additions:
- Solver timeout for EXACT post-explosion solving (falls back to heuristic if exceeded).
- CLI argument so number of dice can be provided from terminal:
    python3 nexus_roller.py 35
    python3 nexus_roller.py -n 35
- Optional flags:
    --seed INT
    --timeout SEC   (exact solver time limit; default 0.75)
    --no-color      (disable ANSI colors)

Flow:
1) Roll initial pool, display PRE-EXPLOSION report.
2) If natural 10s exist, ask whether to explode.
3) If explode, resolve chain explosions and display POST-EXPLOSION report.

Python 3.10+
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
import argparse
import json
import random
import sys
import time


THRESHOLD = 10
DIE_SIDES = 10

# Safety cap: exact solver can still be expensive on huge pools even with timeout.
MAX_EXACT_DICE = 250
DEFAULT_EXACT_TIMEOUT_SEC = 0.75


# -----------------------------
# ANSI pretty output helpers
# -----------------------------
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"

    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    GRAY = "\033[90m"


USE_COLOR = True


def color(text: object, code: str) -> str:
    if not USE_COLOR:
        return str(text)
    return f"{code}{text}{C.RESET}"


def box(title: str) -> str:
    # Title may include ANSI; length is "good enough" visually.
    line = "═" * (len(title) + 2)
    return f"\n╔{line}╗\n║ {title} ║\n╚{line}╝\n"


def _bar(current: int, maximum: int, width: int = 22) -> str:
    if maximum <= 0:
        maximum = 1
    filled = int(round((current / maximum) * width))
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)


def _count_map(values: List[int]) -> Dict[int, int]:
    m: Dict[int, int] = {}
    for v in values:
        m[v] = m.get(v, 0) + 1
    return m


def render_pool_with_explosions(pool_desc: List[int], explosion_rolls: List[int]) -> str:
    """
    Color-code dice in the pool:
    - Exploded dice (originating from explosion rolls) are magenta.
    - Natural 10s (non-exploded) are yellow.
    - All other non-exploded dice are cyan.

    Uses a value->count multiset map of explosion_rolls; for equal values, any instance may be marked.
    """
    exploded_counts = _count_map(explosion_rolls)
    parts: List[str] = ["["]

    for idx, v in enumerate(pool_desc):
        is_exploded = exploded_counts.get(v, 0) > 0
        if is_exploded:
            exploded_counts[v] -= 1
            parts.append(color(str(v), C.MAGENTA + C.BOLD))
        else:
            if v == 10:
                parts.append(color(str(v), C.YELLOW + C.BOLD))
            else:
                parts.append(color(str(v), C.CYAN))

        if idx != len(pool_desc) - 1:
            parts.append(", ")
    parts.append("]")
    return "".join(parts)


# -----------------------------
# Result model
# -----------------------------
@dataclass(frozen=True)
class Result:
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


# -----------------------------
# Core dice + explosion logic
# -----------------------------
def roll_d10(n: int, rng: random.Random) -> List[int]:
    return [rng.randint(1, DIE_SIDES) for _ in range(n)]


def resolve_explosions(current_pool: List[int], rng: random.Random) -> List[int]:
    """
    Explosion rule:
    - For each natural 10 in the current pool, roll one additional die.
    - If any exploded die is also a natural 10, it triggers another roll (chain).
    Returns ONLY the additional dice produced (not including current_pool).
    """
    additional: List[int] = []
    queue = current_pool.count(10)

    while queue > 0:
        new_rolls = roll_d10(queue, rng)
        additional.extend(new_rolls)
        queue = new_rolls.count(10)

    return additional


# -----------------------------
# Heuristic solver (fallback)
# -----------------------------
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


# -----------------------------
# Repair pass (local optimization)
# -----------------------------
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


# -----------------------------
# EXACT solver (branch-and-bound on counts) + timeout
# -----------------------------
def _to_counts(dice: List[int]) -> Tuple[int, ...]:
    counts = [0] * 10  # idx 0->face1 ... 9->face10
    for d in dice:
        counts[d - 1] += 1
    return tuple(counts)


def _counts_to_list_desc(counts: Tuple[int, ...]) -> List[int]:
    out: List[int] = []
    for face in range(10, 0, -1):
        out.extend([face] * counts[face - 1])
    return out


def _subtract_counts(a: Tuple[int, ...], b: Tuple[int, ...]) -> Tuple[int, ...]:
    return tuple(a[i] - b[i] for i in range(10))


def _can_apply(state: Tuple[int, ...], use: Tuple[int, ...]) -> bool:
    return all(use[i] <= state[i] for i in range(10))


def _sum_counts(state: Tuple[int, ...]) -> int:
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
    curr = [0] * 10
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


def compute_result(
    dice_pool_sorted_desc: List[int],
    *,
    exploded: bool,
    explosion_rolls: Optional[List[int]] = None,
    timeout_sec: float,
    mode: str = "exact",
    threshold: int = THRESHOLD,
) -> Result:
    explosion_rolls = explosion_rolls or []

    successes, remainders, used_exact, timed_out = maximize_successes(
        dice_pool_sorted_desc, timeout_sec=timeout_sec, mode=mode, threshold=threshold
    )

    total_sum = sum(dice_pool_sorted_desc)
    max_bound = total_sum // threshold
    remainder_count = len(remainders)

    # Compute overfill (wasted pips in successes)
    success_sum = sum(sum(g) for g in successes)
    overfill = success_sum - (len(successes) * threshold)

    # If we hit the theoretical boundary, it's optimal no matter what.
    verified_optimal = used_exact or (len(successes) == max_bound)

    return Result(
        dice_final_sorted=dice_pool_sorted_desc,
        successes=successes,
        remainders=remainders,
        exploded=exploded,
        explosion_rolls=explosion_rolls,
        total_sum=total_sum,
        max_success_bound=max_bound,
        remainder_count=remainder_count,
        verified_optimal=verified_optimal,
        used_exact_solver=used_exact,
        timed_out=timed_out,
        mode=mode,
        overfill=overfill,
        threshold=threshold,
    )


# -----------------------------
# Pretty reporting
# -----------------------------
def format_report(title: str, result: Result, *, show_explosion_details: bool = True) -> str:
    lines: List[str] = []

    lines.append(box(color(title, C.BOLD + C.CYAN)))

    # Explosion indicator
    if result.exploded:
        boom = color("💥 EXPLOSIONS: ON", C.MAGENTA + C.BOLD)
    else:
        boom = color("⦿ EXPLOSIONS: OFF", C.GRAY)
    lines.append(boom)

    # Solver note
    if result.mode == "fast":
        lines.append(color("⚡ Fast mode: heuristic solver", C.CYAN))
    elif result.mode == "smart":
        lines.append(color("🔧 Smart mode: heuristic + repair pass", C.CYAN))
    elif result.mode == "strict":
        lines.append(color("✓ Strict mode: exact solver", C.GREEN))
    elif result.mode == "exact":
        if result.used_exact_solver:
            lines.append(color("✓ Exact solver: finished", C.GREEN))
        elif result.timed_out:
            lines.append(color("⏱ Exact solver: timed out → heuristic fallback", C.MAGENTA + C.BOLD))
        else:
            lines.append(color("ⓘ Exact mode: pool too large, using heuristic", C.MAGENTA))
    lines.append("")

    # Dice pool
    lines.append(color("Dice Pool:", C.BLUE + C.BOLD))
    if result.exploded and result.explosion_rolls:
        pool_str = render_pool_with_explosions(result.dice_final_sorted, result.explosion_rolls)
        legend = (
            f"  Legend: {color('original', C.CYAN)}  "
            f"{color('10', C.YELLOW + C.BOLD)}  "
            f"{color('exploded', C.MAGENTA + C.BOLD)}"
        )
        lines.append(f"  {pool_str}")
        lines.append(legend)
    else:
        pool_str = render_pool_with_explosions(result.dice_final_sorted, [])
        legend = f"  Legend: {color('10', C.YELLOW + C.BOLD)}  {color('other', C.CYAN)}"
        lines.append(f"  {pool_str}")
        lines.append(legend)
    lines.append("")

    achieved = len(result.successes)
    maxb = result.max_success_bound

    # Totals
    lines.append(color("Totals:", C.BLUE + C.BOLD))
    lines.append(f"  Total Dice: {color(len(result.dice_final_sorted), C.YELLOW)}")
    lines.append(f"  Sum of Dice: {color(result.total_sum, C.YELLOW)}")
    if result.threshold != 10:
        lines.append(f"  Threshold: {color(result.threshold, C.CYAN)}")
    lines.append(f"  Max Success Boundary (floor(total/{result.threshold})): {color(maxb, C.YELLOW)}")
    lines.append(f"  Overfill (wasted pips): {color(result.overfill, C.CYAN)}")

    # Status
    if achieved == maxb:
        status = color("OPTIMAL (hit theoretical ceiling)", C.GREEN + C.BOLD)
    else:
        status = color("Optimality not guaranteed (below ceiling)", C.MAGENTA + C.BOLD) if not result.verified_optimal else color(
            "OPTIMAL (verified by solver)", C.GREEN + C.BOLD
        )
    lines.append(f"  Status: {status}")
    lines.append("")

    # Success meter
    meter = _bar(achieved, maxb, width=22)
    lines.append(color("Success Meter:", C.GREEN + C.BOLD))
    lines.append(f"  [{color(meter, C.GREEN)}]  {color(achieved, C.GREEN + C.BOLD)} / {color(maxb, C.YELLOW)}")
    lines.append("")

    # Explosion details (post only)
    if result.exploded and show_explosion_details:
        lines.append(color("Explosion Rolls:", C.MAGENTA + C.BOLD))
        lines.append(f"  {color(str(sorted(result.explosion_rolls, reverse=True)), C.MAGENTA)}")
        lines.append("")

    # Success list
    lines.append(color(f"Successes ({achieved}):", C.GREEN + C.BOLD))
    for idx, combo in enumerate(result.successes, start=1):
        combo_sum = sum(combo)
        lines.append(
            f"  {color(f'#{idx:02d}', C.GREEN)} {combo}  "
            f"(sum={color(combo_sum, C.GREEN)})"
        )

    # Remainders (COUNT)
    lines.append("")
    lines.append(color("Remainders:", C.RED + C.BOLD))
    lines.append(f"  {color(str(result.remainders), C.RED)}")
    lines.append(f"  Remainder Dice Count: {color(result.remainder_count, C.RED + C.BOLD)}")

    return "\n".join(lines)


def format_json(result: Result) -> str:
    """Format result as JSON."""
    data = asdict(result)
    return json.dumps(data, indent=2)


# -----------------------------
# CLI helpers
# -----------------------------
def ask_yes_no(prompt: str) -> bool:
    while True:
        val = input(prompt).strip().lower()
        if val in ("y", "yes"):
            return True
        if val in ("n", "no"):
            return False
        print("Please answer y/n.")


def ask_int(prompt: str, *, min_value: int = 1, max_value: int = 10_000) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            n = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if n < min_value:
            print(f"Please enter a number >= {min_value}.")
            continue
        if n > max_value:
            print(f"Please enter a number <= {max_value}.")
            continue
        return n


# -----------------------------
# Main flow
# -----------------------------
@dataclass
class Telemetry:
    """Track solver usage statistics during simulation."""
    exact_solver_count: int = 0
    timeout_count: int = 0
    repair_count: int = 0


def run_single_trial(
    *,
    n: int,
    rng: random.Random,
    timeout_sec: float,
    mode: str,
    explode: bool,
    threshold: int,
    telemetry: Optional[Telemetry] = None,
) -> int:
    """
    Run a single trial and return the final success count.

    Used by both run_once() and run_simulation().
    If telemetry is provided, updates solver usage stats.
    """
    initial = roll_d10(n, rng)
    initial_sorted = sorted(initial, reverse=True)

    # Pre-explosion result
    pre_result = compute_result(
        initial_sorted,
        exploded=False,
        timeout_sec=timeout_sec,
        mode=mode,
        threshold=threshold
    )

    # Update telemetry if tracking
    if telemetry is not None:
        if pre_result.used_exact_solver:
            telemetry.exact_solver_count += 1
        if pre_result.timed_out:
            telemetry.timeout_count += 1
        if mode == "smart":
            telemetry.repair_count += 1

    # Handle explosion if enabled
    final_success_count = len(pre_result.successes)
    tens = initial_sorted.count(10)

    if tens > 0 and explode:
        explosion_rolls = resolve_explosions(initial_sorted, rng)
        final_pool = list(initial_sorted)
        final_pool.extend(explosion_rolls)
        final_sorted = sorted(final_pool, reverse=True)

        post_result = compute_result(
            final_sorted,
            exploded=True,
            explosion_rolls=explosion_rolls,
            timeout_sec=timeout_sec,
            mode=mode,
            threshold=threshold
        )
        final_success_count = len(post_result.successes)

        # Update telemetry for post-explosion solve
        if telemetry is not None:
            if post_result.used_exact_solver:
                telemetry.exact_solver_count += 1
            if post_result.timed_out:
                telemetry.timeout_count += 1
            if mode == "smart":
                telemetry.repair_count += 1

    return final_success_count


def render_histogram(success_counts: List[int], width: int = 50) -> str:
    """
    Render ASCII histogram of success count distribution.
    """
    if not success_counts:
        return ""

    # Build distribution
    distribution: Dict[int, int] = {}
    for count in success_counts:
        distribution[count] = distribution.get(count, 0) + 1

    min_val = min(distribution.keys())
    max_val = max(distribution.keys())
    max_freq = max(distribution.values())

    lines: List[str] = []
    lines.append(color("Distribution Histogram:", C.BLUE + C.BOLD))

    for val in range(min_val, max_val + 1):
        freq = distribution.get(val, 0)
        if max_freq > 0:
            bar_len = int((freq / max_freq) * width)
        else:
            bar_len = 0

        bar = "█" * bar_len
        pct = (freq / len(success_counts)) * 100
        lines.append(
            f"  {color(f'{val:3d}', C.CYAN)}: {color(bar, C.GREEN)} "
            f"{color(freq, C.YELLOW)} ({color(f'{pct:5.2f}%', C.GRAY)})"
        )

    return "\n".join(lines)


def run_simulation(
    *,
    n: int,
    num_trials: int,
    seed: Optional[int],
    timeout_sec: float,
    mode: str,
    explode: bool,
    threshold: int,
    output_format: str,
    quiet: bool,
    target: Optional[int] = None,
    show_hist: bool = False,
) -> int:
    """
    Run Monte Carlo simulation with N trials.

    Returns distribution of success counts across all trials.
    If target is specified, also calculates P(successes >= target).
    """
    rng = random.Random(seed)
    success_counts: List[int] = []
    telemetry = Telemetry()

    for _ in range(num_trials):
        count = run_single_trial(
            n=n,
            rng=rng,
            timeout_sec=timeout_sec,
            mode=mode,
            explode=explode,
            threshold=threshold,
            telemetry=telemetry
        )
        success_counts.append(count)

    # Calculate target probability if specified
    target_prob: Optional[float] = None
    target_count: Optional[int] = None
    if target is not None:
        target_count = sum(1 for count in success_counts if count >= target)
        target_prob = target_count / num_trials

    # Output results
    if output_format == "json":
        distribution = {}
        for count in success_counts:
            distribution[count] = distribution.get(count, 0) + 1

        output = {
            "simulation": {
                "trials": num_trials,
                "dice_count": n,
                "threshold": threshold,
                "explode": explode,
                "mode": mode,
                "distribution": distribution,
                "telemetry": {
                    "exact_solver_count": telemetry.exact_solver_count,
                    "timeout_count": telemetry.timeout_count,
                    "repair_count": telemetry.repair_count,
                }
            }
        }
        if target is not None:
            output["simulation"]["target"] = target
            output["simulation"]["target_probability"] = target_prob
            output["simulation"]["target_count"] = target_count
        print(json.dumps(output, indent=2))
    elif quiet:
        mean_successes = sum(success_counts) / len(success_counts)
        print(f"Trials: {num_trials}")
        print(f"Mean successes: {mean_successes:.2f}")
        if target is not None:
            print(f"P(successes >= {target}): {target_prob:.4f}")
    else:
        # Pretty mode - basic summary for now
        mean_successes = sum(success_counts) / len(success_counts)
        min_successes = min(success_counts)
        max_successes = max(success_counts)

        print(box(color("Simulation Results", C.BOLD + C.CYAN)))
        print(f"  Trials: {color(num_trials, C.YELLOW)}")
        print(f"  Dice per trial: {color(n, C.YELLOW)}")
        print(f"  Threshold: {color(threshold, C.CYAN)}")
        print(f"  Explosions: {color('ON' if explode else 'OFF', C.MAGENTA if explode else C.GRAY)}")
        print(f"  Mode: {color(mode, C.CYAN)}")
        print()
        print(f"  Mean successes: {color(f'{mean_successes:.2f}', C.GREEN + C.BOLD)}")
        print(f"  Range: {color(min_successes, C.YELLOW)} - {color(max_successes, C.YELLOW)}")

        # Show telemetry
        print()
        print(color("Solver Telemetry:", C.BLUE + C.BOLD))
        print(f"  Exact solver used: {color(telemetry.exact_solver_count, C.CYAN)} trials")
        print(f"  Timeouts: {color(telemetry.timeout_count, C.MAGENTA if telemetry.timeout_count > 0 else C.GRAY)}")
        print(f"  Repair pass used: {color(telemetry.repair_count, C.CYAN)} trials")

        if target is not None:
            print()
            print(f"  Target: {color(f'≥ {target} successes', C.CYAN)}")
            print(f"  Probability: {color(f'{target_prob:.4f}', C.GREEN + C.BOLD)} ({color(f'{target_prob * 100:.2f}%', C.GREEN)})")
            print(f"  Trials met: {color(f'{target_count}/{num_trials}', C.YELLOW)}")

        if show_hist:
            print()
            print(render_histogram(success_counts))

    return 0


def run_once(
    *,
    n: Optional[int],
    seed: Optional[int],
    timeout_sec: float,
    mode: str = "exact",
    explode_mode: str = "ask",
    dice_injection: Optional[List[int]] = None,
    threshold: int = THRESHOLD,
    output_format: str = "pretty",
    quiet: bool = False,
) -> int:
    rng = random.Random(seed)

    if dice_injection is not None:
        # Use injected dice instead of rolling
        initial = dice_injection
        n = len(initial)
    else:
        if n is None:
            n = ask_int("How many d10 to roll? ", min_value=1, max_value=10_000)
        initial = roll_d10(n, rng)

    initial_sorted = sorted(initial, reverse=True)

    # Pre-explosion report
    pre = compute_result(initial_sorted, exploded=False, timeout_sec=timeout_sec, mode=mode, threshold=threshold)

    # Handle explosion logic
    post: Optional[Result] = None
    tens = initial_sorted.count(10)
    if tens > 0:
        # JSON mode cannot prompt interactively
        if output_format == "json" and explode_mode == "ask":
            explode_mode = "n"

        if explode_mode == "ask":
            if not quiet:
                print(format_report("nexus_roller — PRE-EXPLOSION", pre, show_explosion_details=False))
                print()
            explode = ask_yes_no(color(f"Natural 10s detected: {tens}. Explode? (y/n) ", C.MAGENTA + C.BOLD))
        elif explode_mode == "y":
            explode = True
        else:  # explode_mode == "n"
            explode = False

        if explode:
            explosion_rolls = resolve_explosions(initial_sorted, rng)
            final_pool = list(initial_sorted)
            final_pool.extend(explosion_rolls)
            final_sorted = sorted(final_pool, reverse=True)

            post = compute_result(
                final_sorted,
                exploded=True,
                explosion_rolls=explosion_rolls,
                timeout_sec=timeout_sec,
                mode=mode,
                threshold=threshold,
            )

    # Output results based on format
    if output_format == "json":
        output = {"pre": asdict(pre)}
        if post:
            output["post"] = asdict(post)
        print(json.dumps(output, indent=2))
    elif quiet:
        # Quiet mode: only show final result
        final_result = post if post else pre
        print(f"Successes: {len(final_result.successes)}/{final_result.max_success_bound}")
        print(f"Remainders: {final_result.remainder_count}")
    else:
        # Pretty mode
        if explode_mode != "ask" or tens == 0:
            print(format_report("nexus_roller — PRE-EXPLOSION", pre, show_explosion_details=False))
        if post:
            print(format_report("nexus_roller — POST-EXPLOSION", post, show_explosion_details=True))

    return 0


def parse_args(argv: List[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument("n", nargs="?", type=int, help="number of d10 to roll (optional; otherwise prompt)")
    p.add_argument("-n", "--num", dest="num", type=int, help="number of d10 to roll (same as positional)")
    p.add_argument("--seed", type=int, default=None, help="RNG seed for deterministic rolls")
    p.add_argument("--timeout", type=float, default=DEFAULT_EXACT_TIMEOUT_SEC, help="exact solver timeout in seconds")
    p.add_argument("--no-color", action="store_true", help="disable ANSI color output")
    p.add_argument(
        "--mode",
        choices=["fast", "smart", "exact", "strict"],
        default="exact",
        help="solver mode: fast (heuristic), smart (heuristic+repair), exact (exact+fallback), strict (exact only)"
    )
    p.add_argument(
        "--explode",
        choices=["ask", "y", "n"],
        default="ask",
        help="explosion control: ask (interactive), y (always explode), n (never explode)"
    )
    p.add_argument(
        "--dice",
        type=str,
        default=None,
        help="inject specific dice values (comma-separated, e.g. '10,9,5,3')"
    )
    p.add_argument(
        "--threshold",
        type=int,
        default=THRESHOLD,
        help=f"success threshold (default: {THRESHOLD})"
    )
    p.add_argument(
        "--format",
        choices=["pretty", "json"],
        default="pretty",
        help="output format: pretty (default) or json"
    )
    p.add_argument(
        "--quiet",
        action="store_true",
        help="compact output (only final results)"
    )
    p.add_argument(
        "--simulate",
        type=int,
        default=None,
        metavar="N",
        help="run N Monte Carlo simulation trials instead of single roll"
    )
    p.add_argument(
        "--target",
        type=int,
        default=None,
        metavar="K",
        help="calculate probability of achieving >= K successes (requires --simulate)"
    )
    p.add_argument(
        "--hist",
        action="store_true",
        help="show ASCII histogram of success distribution (requires --simulate, pretty mode only)"
    )
    return p.parse_args(argv)


def main(argv: List[str]) -> int:
    global USE_COLOR

    args = parse_args(argv[1:])
    # Disable colors for JSON mode or if explicitly requested
    USE_COLOR = not args.no_color and args.format != "json"

    n = args.num if args.num is not None else args.n
    if n is not None and n <= 0:
        print("Number of dice must be > 0.", file=sys.stderr)
        return 2

    timeout_sec = float(args.timeout)
    if timeout_sec <= 0:
        print("Timeout must be > 0 seconds.", file=sys.stderr)
        return 2

    threshold = args.threshold
    if threshold < 1:
        print("Threshold must be >= 1.", file=sys.stderr)
        return 2
    if threshold > 100:
        print("Threshold must be <= 100.", file=sys.stderr)
        return 2

    # Validate --target (requires --simulate)
    if args.target is not None:
        if args.simulate is None:
            print("--target requires --simulate.", file=sys.stderr)
            return 2
        if args.target < 0:
            print("Target must be >= 0.", file=sys.stderr)
            return 2

    # Validate --hist (requires --simulate)
    if args.hist:
        if args.simulate is None:
            print("--hist requires --simulate.", file=sys.stderr)
            return 2

    # Simulation mode validation and dispatch
    if args.simulate is not None:
        if args.simulate <= 0:
            print("Simulation trials must be > 0.", file=sys.stderr)
            return 2

        if args.explode == "ask":
            print("Simulation mode requires --explode to be 'y' or 'n' (not 'ask').", file=sys.stderr)
            return 2

        if args.dice:
            print("Simulation mode does not support --dice injection.", file=sys.stderr)
            return 2

        if n is None:
            print("Simulation mode requires dice count to be specified.", file=sys.stderr)
            return 2

        # Default to fast mode for simulation (unless explicitly overridden)
        mode = args.mode
        if mode == "exact" and "--mode" not in argv:
            mode = "fast"

        explode = (args.explode == "y")

        try:
            return run_simulation(
                n=n,
                num_trials=args.simulate,
                seed=args.seed,
                timeout_sec=timeout_sec,
                mode=mode,
                explode=explode,
                threshold=threshold,
                output_format=args.format,
                quiet=args.quiet,
                target=args.target,
                show_hist=args.hist
            )
        except KeyboardInterrupt:
            print("\nCancelled.")
            return 130

    # Single roll mode
    # Parse --dice injection if provided
    dice_injection: Optional[List[int]] = None
    if args.dice:
        try:
            dice_injection = [int(x.strip()) for x in args.dice.split(",")]
            for d in dice_injection:
                if d < 1 or d > 10:
                    print("Dice values must be between 1 and 10.", file=sys.stderr)
                    return 2
        except ValueError:
            print("Invalid --dice format. Use comma-separated integers (e.g., '10,9,5,3').", file=sys.stderr)
            return 2

    try:
        return run_once(
            n=n,
            seed=args.seed,
            timeout_sec=timeout_sec,
            mode=args.mode,
            explode_mode=args.explode,
            dice_injection=dice_injection,
            threshold=threshold,
            output_format=args.format,
            quiet=args.quiet
        )
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))