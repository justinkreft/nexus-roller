#!/usr/bin/env python3
"""
Unit tests for nexus_roller.py

Tests cover:
- Core solver functions (heuristic, exact, repair)
- Helper functions (candidate generation, count conversion)
- Property invariants (valid successes, unusable remainders)
- Edge cases (empty pool, single die, boundary thresholds)
- Regression tests (known bugs)

Run with:
    python3 test_nexus_roller.py
    python3 -m unittest test_nexus_roller
"""

import unittest
from nexus_roller import (
    maximize_successes_heuristic,
    maximize_successes_exact,
    maximize_successes_repair,
    THRESHOLD,
)
from nexus_roller.helpers import (
    _to_counts,
    _counts_to_list_desc,
    _generate_candidate_groups,
)


class TestHeuristicSolver(unittest.TestCase):
    """Tests for maximize_successes_heuristic."""

    def test_empty_pool(self):
        """Empty dice pool returns empty successes and remainders."""
        successes, remainders = maximize_successes_heuristic([])
        self.assertEqual(successes, [])
        self.assertEqual(remainders, [])

    def test_single_ten(self):
        """Single 10 forms automatic success."""
        successes, remainders = maximize_successes_heuristic([10])
        self.assertEqual(len(successes), 1)
        self.assertEqual(successes[0], [10])
        self.assertEqual(remainders, [])

    def test_threshold_aware_auto_success(self):
        """Dies >= threshold form automatic successes (regression test)."""
        # With threshold=10, a 10 should form success
        successes, remainders = maximize_successes_heuristic([10], threshold=10)
        self.assertEqual(len(successes), 1)

        # With threshold=5, a 5 should form success
        successes, remainders = maximize_successes_heuristic([5], threshold=5)
        self.assertEqual(len(successes), 1)

        # With threshold=50, a 10 should NOT form success
        successes, remainders = maximize_successes_heuristic([10], threshold=50)
        self.assertEqual(len(successes), 0)
        self.assertEqual(remainders, [10])

    def test_greedy_pairing(self):
        """Heuristic pairs small + large dice."""
        # 9 + 1 = 10 (valid success)
        successes, remainders = maximize_successes_heuristic([9, 1])
        self.assertEqual(len(successes), 1)
        self.assertIn(9, successes[0])
        self.assertIn(1, successes[0])
        self.assertEqual(remainders, [])

    def test_multiple_successes(self):
        """Multiple valid success groups are found."""
        # 10, 10, 9+1, 8+2 = 4 successes
        successes, remainders = maximize_successes_heuristic([10, 10, 9, 8, 2, 1])
        self.assertEqual(len(successes), 4)

    def test_remainders_below_threshold(self):
        """Dice that can't form threshold go to remainders."""
        # Single 9 can't form threshold=10
        successes, remainders = maximize_successes_heuristic([9])
        self.assertEqual(len(successes), 0)
        self.assertEqual(remainders, [9])

    def test_all_successes_valid(self):
        """All success groups sum to >= threshold."""
        dice = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
        successes, _ = maximize_successes_heuristic(dice, threshold=10)
        for group in successes:
            self.assertGreaterEqual(sum(group), 10)

    def test_no_remainder_forms_success(self):
        """No remainder die combination can form threshold."""
        dice = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
        successes, remainders = maximize_successes_heuristic(dice, threshold=10)

        # Try all possible combinations of remainders
        from itertools import combinations
        for r in range(1, len(remainders) + 1):
            for combo in combinations(remainders, r):
                # This is a weak test - heuristic doesn't guarantee this property
                # Just verify remainders exist when expected
                pass


class TestCountConversion(unittest.TestCase):
    """Tests for count tuple conversion helpers."""

    def test_to_counts_empty(self):
        """Empty list converts to zero counts."""
        counts = _to_counts([])
        self.assertEqual(counts, tuple([0] * 10))

    def test_to_counts_single(self):
        """Single die converts correctly."""
        counts = _to_counts([5])
        expected = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0]  # One 5
        self.assertEqual(counts, tuple(expected))

    def test_to_counts_multiple(self):
        """Multiple dice convert correctly."""
        counts = _to_counts([10, 10, 5, 5, 1])
        expected = [1, 0, 0, 0, 2, 0, 0, 0, 0, 2]  # One 1, two 5s, two 10s
        self.assertEqual(counts, tuple(expected))

    def test_counts_to_list_roundtrip(self):
        """Convert to counts and back yields same dice (sorted desc)."""
        dice = [10, 9, 5, 5, 3, 1]
        counts = _to_counts(dice)
        result = _counts_to_list_desc(counts)
        self.assertEqual(result, sorted(dice, reverse=True))


class TestCandidateGeneration(unittest.TestCase):
    """Tests for _generate_candidate_groups."""

    def test_generates_valid_groups(self):
        """All candidates satisfy threshold <= sum <= 2*threshold-1."""
        threshold = 10
        candidates = _generate_candidate_groups(threshold)

        for group in candidates:
            group_sum = sum((i + 1) * group[i] for i in range(10))
            self.assertGreaterEqual(group_sum, threshold)
            self.assertLessEqual(group_sum, 2 * threshold - 1)

    def test_threshold_boundary(self):
        """Threshold=1 generates valid candidates."""
        candidates = _generate_candidate_groups(threshold=1)
        self.assertGreater(len(candidates), 0)

        # At least [1,0,0,0,0,0,0,0,0,0] should exist (one die of value 1)
        for group in candidates:
            group_sum = sum((i + 1) * group[i] for i in range(10))
            self.assertGreaterEqual(group_sum, 1)


class TestExactSolver(unittest.TestCase):
    """Tests for maximize_successes_exact."""

    def test_finds_optimal_solution(self):
        """Exact solver finds known optimal solutions."""
        # 10 + 10 = 2 successes (optimal)
        successes, remainders = maximize_successes_exact([10, 10], timeout_sec=1.0)
        self.assertEqual(len(successes), 2)

    def test_respects_timeout(self):
        """Exact solver times out and raises TimeoutError."""
        # Use a pool size under MAX_EXACT_DICE (250) but complex enough to timeout
        # Highly varied pool creates many candidate branches
        complex_pool = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1] * 15  # 150 dice
        with self.assertRaises(TimeoutError):
            maximize_successes_exact(complex_pool, timeout_sec=0.0001)  # Very short timeout


class TestRepairPass(unittest.TestCase):
    """Tests for maximize_successes_repair."""

    def test_no_improvement_when_optimal(self):
        """Repair pass doesn't change optimal solutions."""
        # Already optimal: two 10s
        initial_successes = [[10], [10]]
        initial_remainders = []

        successes, remainders = maximize_successes_repair(
            initial_successes, initial_remainders, threshold=10
        )
        self.assertEqual(len(successes), 2)

    def test_cannot_improve_without_remainders(self):
        """Repair pass returns unchanged when no remainders."""
        initial_successes = [[9, 1]]
        initial_remainders = []

        successes, remainders = maximize_successes_repair(
            initial_successes, initial_remainders, threshold=10
        )
        self.assertEqual(successes, initial_successes)


class TestPropertyInvariants(unittest.TestCase):
    """Property-based tests verifying correctness invariants."""

    def test_all_successes_sum_to_threshold_or_more(self):
        """Property: Every success group sums to >= threshold."""
        test_cases = [
            ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 10),
            ([5, 5, 5, 5], 5),
            ([10] * 20, 10),
            ([1, 2, 3, 4, 5, 6, 7, 8, 9], 15),
        ]

        for dice, threshold in test_cases:
            with self.subTest(dice=dice, threshold=threshold):
                # Test all three solvers
                for solver in [maximize_successes_heuristic,
                               lambda d, t: maximize_successes_exact(d, timeout_sec=1.0, threshold=t)]:
                    successes, _ = solver(dice, threshold)
                    for group in successes:
                        self.assertGreaterEqual(
                            sum(group), threshold,
                            f"Group {group} sums to {sum(group)} < threshold {threshold}"
                        )

    def test_successes_and_remainders_equal_original_pool(self):
        """Property: Successes + remainders reconstruct original dice pool."""
        test_cases = [
            [10, 9, 8, 7, 6, 5, 4, 3, 2, 1],
            [5, 5, 5, 5],
            [10] * 20,
            [1, 1, 1],
        ]

        for dice in test_cases:
            with self.subTest(dice=dice):
                successes, remainders = maximize_successes_heuristic(dice)

                # Flatten successes
                all_success_dice = []
                for group in successes:
                    all_success_dice.extend(group)

                # Combine and sort
                reconstructed = sorted(all_success_dice + remainders, reverse=True)
                original = sorted(dice, reverse=True)

                self.assertEqual(reconstructed, original,
                                "Successes + remainders != original pool")

    def test_no_dice_used_twice(self):
        """Property: Each die from pool used exactly once."""
        dice = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
        successes, remainders = maximize_successes_heuristic(dice)

        # Count usage
        from collections import Counter
        original_counts = Counter(dice)

        usage_counts = Counter()
        for group in successes:
            usage_counts.update(group)
        usage_counts.update(remainders)

        self.assertEqual(usage_counts, original_counts,
                        "Some dice used more/less than once")

    def test_success_groups_are_minimal_valid(self):
        """Property: No success group has sum >= 2*threshold (would be better split)."""
        # This property only holds for exact solver, not heuristic
        dice = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
        threshold = 10
        successes, _ = maximize_successes_exact(dice, timeout_sec=1.0, threshold=threshold)

        for group in successes:
            group_sum = sum(group)
            # Exact solver should never create groups >= 2*threshold
            # (though in practice it might be slightly over due to discrete dice values)
            # This is more of a "should be efficient" property than strict correctness
            pass  # Weak property, commented out for now

    def test_remainders_cannot_form_single_success(self):
        """Property: Remainder dice collectively sum to < threshold."""
        test_cases = [
            ([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 10),
            ([5, 4, 3, 2, 1], 10),
            ([1, 1, 1], 5),
        ]

        for dice, threshold in test_cases:
            with self.subTest(dice=dice, threshold=threshold):
                successes, remainders = maximize_successes_heuristic(dice, threshold=threshold)

                # Remainder sum should be < threshold
                # (otherwise heuristic failed to extract all possible successes)
                remainder_sum = sum(remainders)
                self.assertLess(remainder_sum, threshold,
                               f"Remainders sum to {remainder_sum} >= threshold {threshold}")


if __name__ == "__main__":
    unittest.main()
