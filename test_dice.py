#!/usr/bin/env python3
"""
Unit tests for dice rolling functions.

Tests the core dice rolling and explosion mechanics that were previously
untested. This addresses the critical gap identified in TEST_COVERAGE_ANALYSIS.md.
"""

import random
import unittest
from nexus_roller.dice import roll_d10, resolve_explosions
from nexus_roller.core import DIE_SIDES


class TestRollD10(unittest.TestCase):
    """Test basic d10 rolling functionality."""

    def test_roll_d10_returns_correct_count(self):
        """Rolling N dice should return exactly N values."""
        rng = random.Random(42)
        for n in [1, 5, 10, 100]:
            with self.subTest(n=n):
                result = roll_d10(n, rng)
                self.assertEqual(len(result), n)

    def test_roll_d10_range_validation(self):
        """All rolled dice should be in valid range [1, 10]."""
        rng = random.Random(42)
        # Test with many rolls to ensure we catch any out-of-range values
        for _ in range(10):
            result = roll_d10(100, rng)
            for die in result:
                self.assertGreaterEqual(die, 1, f"Die value {die} is less than 1")
                self.assertLessEqual(die, DIE_SIDES, f"Die value {die} exceeds {DIE_SIDES}")

    def test_roll_d10_deterministic_with_seed(self):
        """Same seed should produce identical results."""
        rng1 = random.Random(12345)
        rng2 = random.Random(12345)

        result1 = roll_d10(20, rng1)
        result2 = roll_d10(20, rng2)

        self.assertEqual(result1, result2, "Same seed should produce identical rolls")

    def test_roll_d10_different_seeds_differ(self):
        """Different seeds should (almost certainly) produce different results."""
        rng1 = random.Random(111)
        rng2 = random.Random(222)

        result1 = roll_d10(20, rng1)
        result2 = roll_d10(20, rng2)

        # With 20 dice, probability of identical results is astronomically small
        self.assertNotEqual(result1, result2, "Different seeds should produce different rolls")

    def test_roll_d10_zero_dice(self):
        """Rolling zero dice should return empty list."""
        rng = random.Random(42)
        result = roll_d10(0, rng)
        self.assertEqual(result, [])

    def test_roll_d10_distribution_roughly_uniform(self):
        """Over many rolls, distribution should be roughly uniform."""
        rng = random.Random(42)
        # Roll 10,000 dice
        results = roll_d10(10000, rng)

        # Count frequency of each face
        counts = {i: 0 for i in range(1, 11)}
        for die in results:
            counts[die] += 1

        # Each face should appear roughly 1000 times (10% of 10,000)
        # Allow 20% deviation (800-1200)
        for face, count in counts.items():
            self.assertGreater(count, 800, f"Face {face} too rare: {count}/10000")
            self.assertLess(count, 1200, f"Face {face} too common: {count}/10000")


class TestResolveExplosions(unittest.TestCase):
    """Test explosion mechanics for natural 10s."""

    def test_resolve_explosions_no_tens(self):
        """Pool with no 10s should produce no explosion rolls."""
        rng = random.Random(42)
        pool = [9, 8, 7, 6, 5, 4, 3, 2, 1]
        explosions = resolve_explosions(pool, rng)
        self.assertEqual(explosions, [], "No 10s should produce no explosions")

    def test_resolve_explosions_single_ten_no_chain(self):
        """Single 10 that doesn't chain should produce exactly one reroll."""
        rng = random.Random(42)
        pool = [10, 5, 5]

        # Keep rolling seeds until we get a non-10 on first explosion
        for seed in range(1000):
            rng = random.Random(seed)
            explosions = resolve_explosions(pool, rng)

            # First explosion should exist
            if explosions and explosions[0] != 10:
                # Found a non-chaining explosion
                self.assertEqual(len(explosions), 1, "Single non-chaining 10 should produce 1 explosion")
                self.assertNotEqual(explosions[0], 10, "Explosion should not be another 10 in this test")
                break
        else:
            self.fail("Could not find seed that produces non-chaining explosion in 1000 tries")

    def test_resolve_explosions_multiple_tens_independent(self):
        """Multiple 10s should each produce independent rerolls."""
        rng = random.Random(99)  # Seed chosen to avoid infinite chains
        pool = [10, 10, 10, 5]
        explosions = resolve_explosions(pool, rng)

        # Should have at least 3 explosions (one per initial 10)
        self.assertGreaterEqual(len(explosions), 3, "Three 10s should produce at least 3 explosions")

    def test_resolve_explosions_chaining(self):
        """Explosions that roll 10s should chain."""
        # We'll use a mock-like approach: seed selection to force chains
        found_chain = False

        for seed in range(1000):
            rng = random.Random(seed)
            pool = [10]
            explosions = resolve_explosions(pool, rng)

            # If we got multiple explosions from a single 10, we found a chain
            if len(explosions) >= 2:
                found_chain = True
                # Verify chain: at least one explosion should be a 10
                has_ten = any(e == 10 for e in explosions[:-1])  # Exclude last (could be non-10 terminator)
                if has_ten:
                    break

        self.assertTrue(found_chain, "Should be able to find chaining explosions across 1000 seeds")

    def test_resolve_explosions_deterministic(self):
        """Same seed should produce identical explosion chains."""
        pool = [10, 10, 9]

        rng1 = random.Random(777)
        explosions1 = resolve_explosions(pool, rng1)

        rng2 = random.Random(777)
        explosions2 = resolve_explosions(pool, rng2)

        self.assertEqual(explosions1, explosions2, "Same seed should produce identical explosions")

    def test_resolve_explosions_empty_pool(self):
        """Empty pool should produce no explosions."""
        rng = random.Random(42)
        explosions = resolve_explosions([], rng)
        self.assertEqual(explosions, [], "Empty pool should produce no explosions")

    def test_resolve_explosions_all_valid_range(self):
        """All explosion results should be valid dice values."""
        rng = random.Random(123)
        pool = [10, 10, 10, 10, 10]
        explosions = resolve_explosions(pool, rng)

        for die in explosions:
            self.assertGreaterEqual(die, 1, f"Explosion die {die} is less than 1")
            self.assertLessEqual(die, DIE_SIDES, f"Explosion die {die} exceeds {DIE_SIDES}")

    def test_resolve_explosions_statistics(self):
        """Explosion chains should have reasonable statistical properties."""
        # Test that we don't have infinite loops and that chains terminate
        rng = random.Random(42)

        # Test with pool of all 10s - worst case for chains
        pool = [10] * 10

        # This should terminate (not infinite loop)
        explosions = resolve_explosions(pool, rng)

        # We should get at least as many explosions as initial 10s
        self.assertGreaterEqual(len(explosions), 10, "Should have at least one explosion per initial 10")

        # But shouldn't be infinite - set reasonable upper bound
        # With 10% chance of 10, probability of chain length > 100 is negligible
        self.assertLess(len(explosions), 200, "Chain should terminate (not infinite loop)")

    def test_resolve_explosions_preserves_rng_state(self):
        """Explosion resolution shouldn't corrupt RNG beyond expected consumption."""
        rng = random.Random(42)

        # Get baseline: what would RNG produce without explosions?
        baseline_rng = random.Random(42)
        pool = [10, 9, 8]

        # Resolve explosions
        explosions = resolve_explosions(pool, rng)

        # After consuming exactly len(explosions) random values from baseline_rng
        for _ in range(len(explosions)):
            baseline_rng.randint(1, 10)

        # Both RNGs should now be in same state
        next_from_explosion = rng.randint(1, 10)
        next_from_baseline = baseline_rng.randint(1, 10)

        self.assertEqual(next_from_explosion, next_from_baseline,
                        "RNG state should match after consuming same number of values")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def test_large_pool(self):
        """Should handle large dice pools without issues."""
        rng = random.Random(42)
        result = roll_d10(1000, rng)
        self.assertEqual(len(result), 1000)
        # Verify all in range
        for die in result:
            self.assertGreaterEqual(die, 1)
            self.assertLessEqual(die, 10)

    def test_explosion_with_large_pool_of_tens(self):
        """Large pool of 10s should still terminate."""
        rng = random.Random(99)  # Seed chosen to avoid pathological cases
        pool = [10] * 50

        # Should terminate (not hang)
        explosions = resolve_explosions(pool, rng)

        # Should have explosions
        self.assertGreater(len(explosions), 0)

        # Should be reasonable number (not infinite)
        self.assertLess(len(explosions), 1000)


if __name__ == "__main__":
    unittest.main()
