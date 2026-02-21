"""
CLI interface (argument parsing, user prompts, main entry point).
"""

from dataclasses import asdict
from typing import List, Optional
import argparse
import json
import random
import sys

from .core import (
    THRESHOLD, DEFAULT_EXACT_TIMEOUT_SEC, Result,
    MAX_USER_DICE, MAX_THRESHOLD_VALUE, MIN_THRESHOLD_VALUE
)
from .dice import roll_d10, resolve_explosions
from .simulation import compute_result, run_simulation
from .formatters import format_report, color, C
from . import formatters


def ask_yes_no(prompt: str) -> bool:
    """Prompt user for yes/no answer."""
    while True:
        val = input(prompt).strip().lower()
        if val in ("y", "yes"):
            return True
        if val in ("n", "no"):
            return False
        print("Please answer y/n.")


def ask_int(prompt: str, *, min_value: int = 1, max_value: int = MAX_USER_DICE) -> int:
    """Prompt user for integer within range."""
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
    """Run a single dice roll (non-simulation mode)."""
    rng = random.Random(seed)

    if dice_injection is not None:
        # Use injected dice instead of rolling
        initial = dice_injection
        n = len(initial)
    else:
        if n is None:
            n = ask_int("How many d10 to roll? ", min_value=1, max_value=MAX_USER_DICE)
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
    """Parse command-line arguments."""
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


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    if argv is None:
        argv = sys.argv
    args = parse_args(argv[1:])
    # Disable colors for JSON mode or if explicitly requested
    formatters.USE_COLOR = not args.no_color and args.format != "json"

    n = args.num if args.num is not None else args.n
    if n is not None and n <= 0:
        print("Number of dice must be > 0.", file=sys.stderr)
        return 2

    timeout_sec = float(args.timeout)
    if timeout_sec <= 0:
        print("Timeout must be > 0 seconds.", file=sys.stderr)
        return 2

    threshold = args.threshold
    if threshold < MIN_THRESHOLD_VALUE:
        print(f"Threshold must be >= {MIN_THRESHOLD_VALUE}.", file=sys.stderr)
        return 2
    if threshold > MAX_THRESHOLD_VALUE:
        print(f"Threshold must be <= {MAX_THRESHOLD_VALUE}.", file=sys.stderr)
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
