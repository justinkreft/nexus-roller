#!/usr/bin/env python3
"""
Functional tests for TUI using Textual's pilot feature.

Tests basic TUI operations without requiring user interaction.
"""

import asyncio
from nexus_roller.tui import NexusRollerApp


async def test_tui_basic_interaction():
    """Test basic TUI interactions using pilot."""
    app = NexusRollerApp()

    async with app.run_test() as pilot:
        # Wait for app to start
        await pilot.pause()

        # Check that key widgets exist
        assert app.query_one("#dice_input") is not None
        assert app.query_one("#mode_select") is not None
        assert app.query_one("#explode_select") is not None
        assert app.query_one("#threshold_input") is not None
        assert app.query_one("#roll_button") is not None
        assert app.query_one("#clear_button") is not None
        assert app.query_one("#result_display") is not None

        print("✓ All widgets found")

        # Test setting dice count
        dice_input = app.query_one("#dice_input")
        dice_input.value = "10"
        await pilot.pause()

        print("✓ Dice input set to 10")

        # Test clicking roll button
        roll_button = app.query_one("#roll_button")
        await pilot.click("#roll_button")
        await pilot.pause()

        print("✓ Roll button clicked")

        # Check that result display was updated
        result_display = app.query_one("#result_display")
        result_text = result_display.renderable
        assert "NEXUS ROLLER" in str(result_text)

        print("✓ Results displayed")

        # Test clear button
        await pilot.click("#clear_button")
        await pilot.pause()

        result_text = result_display.renderable
        assert "Ready to roll" in str(result_text)

        print("✓ Clear button works")

        # Test keyboard shortcut for roll
        dice_input.value = "5"
        await pilot.press("r")
        await pilot.pause()

        result_text = result_display.renderable
        assert "NEXUS ROLLER" in str(result_text)

        print("✓ Keyboard shortcut 'r' works")

        # Test quit shortcut (without actually quitting in test)
        # await pilot.press("q")
        # App would quit here, so we skip it in test

        print("✓ All tests passed!")


async def test_tui_validation():
    """Test input validation."""
    app = NexusRollerApp()

    async with app.run_test() as pilot:
        await pilot.pause()

        # Test invalid dice count
        dice_input = app.query_one("#dice_input")
        dice_input.value = "not_a_number"

        await pilot.click("#roll_button")
        await pilot.pause()

        result_display = app.query_one("#result_display")
        result_text = str(result_display.renderable)
        assert "Error" in result_text or "valid number" in result_text

        print("✓ Validation: Invalid dice count rejected")

        # Test zero dice count
        dice_input.value = "0"
        await pilot.click("#roll_button")
        await pilot.pause()

        result_text = str(result_display.renderable)
        assert "Error" in result_text or "> 0" in result_text

        print("✓ Validation: Zero dice count rejected")

        # Test valid roll
        dice_input.value = "5"
        await pilot.click("#roll_button")
        await pilot.pause()

        result_text = str(result_display.renderable)
        assert "NEXUS ROLLER" in result_text

        print("✓ Validation: Valid input accepted")


async def test_tui_modes():
    """Test different solver modes."""
    app = NexusRollerApp()

    async with app.run_test() as pilot:
        await pilot.pause()

        dice_input = app.query_one("#dice_input")
        mode_select = app.query_one("#mode_select")
        result_display = app.query_one("#result_display")

        dice_input.value = "8"

        # Test each mode
        for mode_value, mode_name in [("fast", "fast"), ("smart", "smart"), ("exact", "exact")]:
            mode_select.value = mode_value
            await pilot.pause()

            await pilot.click("#roll_button")
            await pilot.pause()

            result_text = str(result_display.renderable)
            assert "NEXUS ROLLER" in result_text
            assert mode_name in result_text.lower()

            print(f"✓ Mode '{mode_name}' works")


async def main():
    """Run all tests."""
    print("=" * 60)
    print("TUI Functional Tests")
    print("=" * 60)
    print()

    try:
        print("Test 1: Basic Interaction")
        print("-" * 60)
        await test_tui_basic_interaction()
        print()

        print("Test 2: Input Validation")
        print("-" * 60)
        await test_tui_validation()
        print()

        print("Test 3: Solver Modes")
        print("-" * 60)
        await test_tui_modes()
        print()

        print("=" * 60)
        print("All TUI tests passed! ✓")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
