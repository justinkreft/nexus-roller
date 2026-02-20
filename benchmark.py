#!/usr/bin/env python3
"""
Performance benchmarks for nexus_roller solvers.

Measures solver performance across different pool sizes and modes.
Useful for identifying performance regressions and optimization opportunities.

Usage:
    python3 benchmark.py
"""

import random
import time
from statistics import mean, stdev
from nexus_roller import (
    maximize_successes_heuristic,
    maximize_successes_exact,
    maximize_successes_repair,
)
from nexus_roller.dice import roll_d10


def benchmark_solver(solver_name, solver_func, dice_pool, iterations=100):
    """
    Benchmark a solver function.

    Args:
        solver_name: Display name of solver
        solver_func: Function to benchmark
        dice_pool: Dice pool to test
        iterations: Number of iterations to run

    Returns:
        dict with timing statistics
    """
    times = []

    for _ in range(iterations):
        start = time.perf_counter()
        try:
            solver_func(dice_pool)
            end = time.perf_counter()
            times.append((end - start) * 1000)  # Convert to ms
        except TimeoutError:
            # Exact solver timed out
            times.append(float('inf'))

    # Filter out timeouts for stats
    valid_times = [t for t in times if t != float('inf')]
    timeout_count = len(times) - len(valid_times)

    if valid_times:
        return {
            'solver': solver_name,
            'pool_size': len(dice_pool),
            'iterations': iterations,
            'mean_ms': mean(valid_times),
            'stdev_ms': stdev(valid_times) if len(valid_times) > 1 else 0,
            'min_ms': min(valid_times),
            'max_ms': max(valid_times),
            'timeouts': timeout_count,
        }
    else:
        return {
            'solver': solver_name,
            'pool_size': len(dice_pool),
            'iterations': iterations,
            'mean_ms': float('inf'),
            'stdev_ms': 0,
            'min_ms': float('inf'),
            'max_ms': float('inf'),
            'timeouts': timeout_count,
        }


def format_benchmark_result(result):
    """Format benchmark result for display."""
    lines = []
    lines.append(f"\n{result['solver']} (pool size: {result['pool_size']})")
    lines.append("-" * 60)

    if result['mean_ms'] == float('inf'):
        lines.append(f"  All runs timed out ({result['timeouts']}/{result['iterations']})")
    else:
        lines.append(f"  Mean:    {result['mean_ms']:.3f} ms")
        lines.append(f"  Stdev:   {result['stdev_ms']:.3f} ms")
        lines.append(f"  Min:     {result['min_ms']:.3f} ms")
        lines.append(f"  Max:     {result['max_ms']:.3f} ms")
        if result['timeouts'] > 0:
            lines.append(f"  Timeouts: {result['timeouts']}/{result['iterations']}")

    return "\n".join(lines)


def main():
    """Run benchmark suite."""
    print("=" * 60)
    print("nexus_roller Performance Benchmarks")
    print("=" * 60)

    # Set up deterministic RNG
    rng = random.Random(42)

    # Test configurations
    pool_sizes = [10, 25, 50, 100, 150]
    iterations = 50

    print(f"\nConfiguration:")
    print(f"  Iterations per test: {iterations}")
    print(f"  Seed: 42 (deterministic)")
    print(f"  Exact solver timeout: 0.75s")

    results = []

    for pool_size in pool_sizes:
        print(f"\n{'=' * 60}")
        print(f"Pool Size: {pool_size} dice")
        print('=' * 60)

        # Generate test pool
        dice = sorted(roll_d10(pool_size, rng), reverse=True)

        # Benchmark heuristic
        result = benchmark_solver(
            "Heuristic (fast)",
            lambda d: maximize_successes_heuristic(d, threshold=10),
            dice,
            iterations
        )
        results.append(result)
        print(format_benchmark_result(result))

        # Benchmark repair (smart)
        result = benchmark_solver(
            "Heuristic + Repair (smart)",
            lambda d: maximize_successes_repair(
                *maximize_successes_heuristic(d, threshold=10),
                threshold=10
            ),
            dice,
            iterations
        )
        results.append(result)
        print(format_benchmark_result(result))

        # Benchmark exact (with timeout)
        # Only test exact on smaller pools to avoid long waits
        if pool_size <= 100:
            result = benchmark_solver(
                "Exact (with 0.75s timeout)",
                lambda d: maximize_successes_exact(d, timeout_sec=0.75, threshold=10),
                dice,
                iterations
            )
            results.append(result)
            print(format_benchmark_result(result))

    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)

    # Group by solver
    solvers = {}
    for r in results:
        solver_name = r['solver']
        if solver_name not in solvers:
            solvers[solver_name] = []
        solvers[solver_name].append(r)

    for solver_name, solver_results in solvers.items():
        print(f"\n{solver_name}:")
        for r in solver_results:
            if r['mean_ms'] == float('inf'):
                status = "ALL TIMEOUTS"
            elif r['timeouts'] > 0:
                status = f"{r['mean_ms']:.2f}ms (with {r['timeouts']} timeouts)"
            else:
                status = f"{r['mean_ms']:.2f}ms"
            print(f"  {r['pool_size']:3d} dice: {status}")

    print("\n" + "=" * 60)
    print("Benchmark complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
