#!/usr/bin/env python3
"""
Test TUI markup by simulating a roll programmatically.
"""

from nexus_roller.tui import NexusRollerApp


def test_markup():
    """Test that markup doesn't throw MarkupError."""
    app = NexusRollerApp()

    # Simulate setting inputs programmatically
    # We'll create the app but test format_dice_pool directly

    # Test format_dice_pool with various scenarios
    try:
        # Normal dice pool
        result1 = app.format_dice_pool([10, 9, 5, 3, 1])
        print(f"✓ Normal pool: {result1}")

        # Pool with explosions
        result2 = app.format_dice_pool([10, 9, 5, 5, 3, 1], explosions=[5, 3])
        print(f"✓ Pool with explosions: {result2}")

        # All 10s
        result3 = app.format_dice_pool([10, 10, 10])
        print(f"✓ All 10s: {result3}")

        # No 10s
        result4 = app.format_dice_pool([9, 8, 7, 6])
        print(f"✓ No 10s: {result4}")

        print("\n✓ All markup tests passed - no MarkupError!")
        return 0

    except Exception as e:
        print(f"\n✗ Markup error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(test_markup())
