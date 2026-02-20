#!/usr/bin/env python3
"""
Test explosion prompt buttons appear.
"""

import asyncio
from nexus_roller.tui import NexusRollerApp


async def test_explosion_buttons():
    """Test that explosion buttons appear when rolling 10s in ask mode."""
    app = NexusRollerApp()

    async with app.run_test() as pilot:
        await pilot.pause()

        # Set up for explosion scenario
        dice_input = app.query_one("#dice_input")
        mode_select = app.query_one("#mode_select")
        explode_select = app.query_one("#explode_select")
        explosion_buttons = app.query_one("#explosion_buttons_container")

        # Configure for ask mode
        dice_input.value = "20"  # More dice = better chance of 10s
        explode_select.value = "ask"
        await pilot.pause()

        # Check initial state
        print(f"Initial button display: {explosion_buttons.display}")
        print(f"Initial button classes: {explosion_buttons.classes}")

        # Roll multiple times to ensure we get 10s
        for attempt in range(5):
            app.roll_dice()
            await pilot.pause()

            # Check if we have pending explosion
            if app.pending_explosion:
                print(f"\n✓ Pending explosion detected on attempt {attempt + 1}")
                print(f"  Button display: {explosion_buttons.display}")
                print(f"  Button classes: {explosion_buttons.classes}")
                print(f"  Button has 'visible' class: {'visible' in explosion_buttons.classes}")

                # Check if buttons are visible
                if 'visible' in explosion_buttons.classes:
                    print("✓ Explosion buttons should be visible!")
                else:
                    print("✗ Explosion buttons NOT visible - class not applied")

                return 0

        print("\n✗ No natural 10s rolled in 5 attempts (unlikely but possible)")
        print("Try running again or use --dice injection in real TUI")
        return 1


if __name__ == "__main__":
    exit(asyncio.run(test_explosion_buttons()))
