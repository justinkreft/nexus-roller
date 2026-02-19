#!/usr/bin/env python3
"""
test.py — Manual smoke test harness for nexus_roller

Runs basic functionality tests with 30-second timeout per test.
Alerts if any test exceeds timeout (indicates performance regression).

Usage:
    python3 test.py
"""

import subprocess
import sys
import time
from typing import List, Tuple


TIMEOUT_SEC = 10
TESTS = [
    ("Basic roll", ["python3", "nexus_roller.py", "8", "--seed", "42", "--explode", "n"]),
    ("Fast mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "fast", "--explode", "n"]),
    ("Smart mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "smart", "--explode", "n"]),
    ("Exact mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "exact", "--explode", "n"]),
    ("Threshold 7", ["python3", "nexus_roller.py", "8", "--seed", "42", "--threshold", "7", "--explode", "n"]),
    ("JSON output", ["python3", "nexus_roller.py", "5", "--seed", "42", "--format", "json", "--explode", "n"]),
    ("Quiet mode", ["python3", "nexus_roller.py", "5", "--seed", "42", "--quiet", "--explode", "n"]),
]


def run_test(name: str, cmd: List[str]) -> Tuple[bool, float]:
    """
    Run a test command with timeout.

    Returns: (success, elapsed_time)
    """
    start = time.time()
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=TIMEOUT_SEC,
            text=True
        )
        elapsed = time.time() - start

        if result.returncode != 0:
            print(f"  ✗ FAILED (exit code {result.returncode})")
            if result.stderr:
                print(f"    stderr: {result.stderr[:200]}")
            return False, elapsed

        return True, elapsed

    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"  ✗ TIMEOUT (>{TIMEOUT_SEC}s) ⚠️  PERFORMANCE REGRESSION")
        return False, elapsed


def main() -> int:
    print("nexus_roller smoke tests")
    print("=" * 50)
    print(f"Timeout per test: {TIMEOUT_SEC}s\n")

    passed = 0
    failed = 0

    for name, cmd in TESTS:
        print(f"Running: {name}")
        success, elapsed = run_test(name, cmd)

        if success:
            if elapsed > TIMEOUT_SEC * 0.5:
                # Warn if > 50% of timeout (15s)
                print(f"  ✓ PASSED ({elapsed:.2f}s) ⚠️  SLOW")
            else:
                print(f"  ✓ PASSED ({elapsed:.2f}s)")
            passed += 1
        else:
            failed += 1
        print()

    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
