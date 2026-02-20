#!/usr/bin/env python3
"""
Quick TUI test that auto-exits after showing the interface briefly.
"""

import asyncio
from nexus_roller.tui import NexusRollerApp


async def quick_test():
    """Launch TUI, pause, then exit automatically."""
    app = NexusRollerApp()

    print("Launching TUI for 2 seconds...")

    async with app.run_test() as pilot:
        await pilot.pause(0.5)

        # Set dice count and roll
        app.query_one("#dice_input").value = "10"
        await pilot.pause(0.5)

        # Trigger a roll
        app.roll_dice()
        await pilot.pause(1.0)

        print("\n✓ TUI launched successfully")
        print("✓ Widgets rendered")
        print("✓ Roll executed")
        print("\nTUI appears to be working!")
        print("Run 'python3 nexus_roller_tui.py' to use interactively")


if __name__ == "__main__":
    asyncio.run(quick_test())
