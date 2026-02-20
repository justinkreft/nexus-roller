#!/usr/bin/env python3
"""
Test TUI rendering through actual Textual widgets.
"""

from textual.app import App
from textual.widgets import Static
from nexus_roller.tui import NexusRollerApp


async def test_render():
    """Test rendering markup through Static widget."""
    app = NexusRollerApp()

    async with app.run_test() as pilot:
        await pilot.pause()

        # Get the result display
        result_display = app.query_one("#result_display")

        # Test simple markup
        try:
            result_display.update("[bold cyan]Test[/]")
            await pilot.pause()
            print("✓ Simple markup works")

            # Test format_dice_pool output
            formatted = app.format_dice_pool([10, 9, 5])
            print(f"  Formatted: {formatted}")

            result_display.update(formatted)
            await pilot.pause()
            print("✓ Dice pool formatting works")

            # Test full roll output
            app.query_one("#dice_input").value = "5"
            await pilot.pause()

            # Trigger roll
            app.roll_dice()
            await pilot.pause()
            print("✓ Full roll works")

            return 0

        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return 1


if __name__ == "__main__":
    import asyncio
    exit(asyncio.run(test_render()))
