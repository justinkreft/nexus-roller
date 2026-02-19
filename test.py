#!/usr/bin/env python3
"""
test.py — Manual smoke test harness for nexus_roller

Runs basic functionality tests with 10-second timeout per test.
Alerts if any test exceeds timeout (indicates performance regression).
Validates output format for quiet and JSON modes.

Usage:
    python3 test.py
"""

import json
import re
import subprocess
import sys
import time
from typing import List, Optional, Tuple


TIMEOUT_SEC = 10
TESTS = [
    ("Basic roll", ["python3", "nexus_roller.py", "8", "--seed", "42", "--explode", "n"], None),
    ("Fast mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "fast", "--explode", "n"], None),
    ("Smart mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "smart", "--explode", "n"], None),
    ("Exact mode", ["python3", "nexus_roller.py", "8", "--seed", "42", "--mode", "exact", "--explode", "n"], None),
    ("Threshold 7", ["python3", "nexus_roller.py", "8", "--seed", "42", "--threshold", "7", "--explode", "n"], None),
    ("JSON output", ["python3", "nexus_roller.py", "5", "--seed", "42", "--format", "json", "--explode", "n"], "json"),
    ("Quiet mode", ["python3", "nexus_roller.py", "5", "--seed", "42", "--quiet", "--explode", "n"], "quiet"),
]


def validate_output(stdout: str, validation_type: Optional[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate output format.

    Returns: (valid, error_message)
    """
    if validation_type == "quiet":
        # Check for "Successes: N/M" pattern
        if not re.search(r"Successes:\s+\d+/\d+", stdout):
            return False, "Missing 'Successes: N/M' pattern"
        if not re.search(r"Remainders:\s+\d+", stdout):
            return False, "Missing 'Remainders: N' pattern"
        return True, None

    elif validation_type == "json":
        # Check if valid JSON
        try:
            data = json.loads(stdout)
            if "pre" not in data:
                return False, "Missing 'pre' key in JSON output"
            return True, None
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON: {e}"

    return True, None


def run_test(name: str, cmd: List[str], validation_type: Optional[str]) -> Tuple[bool, float]:
    """
    Run a test command with timeout and output validation.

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

        # Validate output format if specified
        valid, error_msg = validate_output(result.stdout, validation_type)
        if not valid:
            print(f"  ✗ FAILED (output validation)")
            print(f"    {error_msg}")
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

    for name, cmd, validation_type in TESTS:
        print(f"Running: {name}")
        success, elapsed = run_test(name, cmd, validation_type)

        if success:
            if elapsed > TIMEOUT_SEC * 0.5:
                # Warn if > 50% of timeout (5s)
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
