"""
Monte Carlo simulation engine.
"""

from typing import List, Optional
import json
import random

from .core import Result, Telemetry, THRESHOLD
from .dice import roll_d10, resolve_explosions
from .solvers import maximize_successes
from .formatters import box, color, render_histogram, C


def compute_result(
    dice_pool_sorted_desc: List[int],
    *,
    exploded: bool,
    explosion_rolls: Optional[List[int]] = None,
    timeout_sec: float,
    mode: str = "exact",
    threshold: int = THRESHOLD,
) -> Result:
    """Create a Result dataclass from a dice pool and solver output."""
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
