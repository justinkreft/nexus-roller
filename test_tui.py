#!/usr/bin/env python3
"""
Comprehensive TUI tests for nexus_roller.

Consolidates all TUI-related tests into a single organized file.
Tests cover imports, markup rendering, widget behavior, and full workflows.

Run with:
    python3 test_tui.py
    python3 -m unittest test_tui
"""

import unittest
import asyncio
from nexus_roller.tui import NexusRollerApp


class TestTUIBasics(unittest.TestCase):
    """Basic TUI instantiation and import tests."""

    def test_imports_successful(self):
        """TUI module imports without errors."""
        from nexus_roller.tui import NexusRollerApp, ResultDisplay, ControlPanel
        self.assertTrue(True)  # If we got here, imports worked

    def test_app_instantiation(self):
        """NexusRollerApp can be instantiated."""
        app = NexusRollerApp()
        self.assertIsNotNone(app)
        self.assertIsNotNone(app.rng)
        self.assertIsNone(app.pending_explosion)
        self.assertEqual(app.current_result_text, "")

    def test_app_has_required_attributes(self):
        """App has all required state attributes."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'rng'))
        self.assertTrue(hasattr(app, 'pending_explosion'))
        self.assertTrue(hasattr(app, 'current_result_text'))


class TestTUIMarkup(unittest.TestCase):
    """Markup and formatting tests."""

    def test_dice_pool_formatting(self):
        """format_dice_pool returns valid markup."""
        app = NexusRollerApp()

        # Normal pool
        result = app.format_dice_pool([10, 9, 5, 3, 1])
        self.assertIsInstance(result, str)
        self.assertIn("10", result)
        self.assertIn("9", result)

    def test_dice_pool_with_explosions(self):
        """format_dice_pool handles explosion dice correctly."""
        app = NexusRollerApp()

        result = app.format_dice_pool([10, 9, 5, 5, 3, 1], explosions=[5, 3])
        self.assertIsInstance(result, str)
        # Should have markup tags for coloring
        self.assertTrue(len(result) > 0)

    def test_dice_pool_all_tens(self):
        """format_dice_pool handles all 10s."""
        app = NexusRollerApp()

        result = app.format_dice_pool([10, 10, 10])
        self.assertIn("10", result)

    def test_dice_pool_no_tens(self):
        """format_dice_pool handles no 10s."""
        app = NexusRollerApp()

        result = app.format_dice_pool([9, 8, 7, 6])
        self.assertIn("9", result)
        self.assertNotIn("10", result)


class TestTUIFunctional(unittest.TestCase):
    """Functional tests using Textual's pilot."""

    def test_widgets_exist(self):
        """All required widgets are present."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Check all widgets exist
                self.assertIsNotNone(app.query_one("#dice_input"))
                self.assertIsNotNone(app.query_one("#mode_select"))
                self.assertIsNotNone(app.query_one("#explode_select"))
                self.assertIsNotNone(app.query_one("#roll_button"))
                self.assertIsNotNone(app.query_one("#clear_button"))
                self.assertIsNotNone(app.query_one("#result_display"))
                self.assertIsNotNone(app.query_one("#result_text"))
                self.assertIsNotNone(app.query_one("#explosion_buttons_container"))

        asyncio.run(run_test())

    def test_dice_input_accepts_value(self):
        """Dice input field accepts numeric values."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                dice_input = app.query_one("#dice_input")
                dice_input.value = "10"
                await pilot.pause()

                self.assertEqual(dice_input.value, "10")

        asyncio.run(run_test())

    def test_roll_dice_method_works(self):
        """roll_dice() executes without errors."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Set dice count
                app.query_one("#dice_input").value = "5"
                await pilot.pause()

                # Roll dice
                app.roll_dice()
                await pilot.pause()

                # Check that result was updated
                self.assertTrue(len(app.current_result_text) > 0)
                self.assertIn("NEXUS ROLLER", app.current_result_text)

        asyncio.run(run_test())

    def test_clear_button_resets_display(self):
        """Clear button resets result display."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Roll first
                app.query_one("#dice_input").value = "5"
                app.roll_dice()
                await pilot.pause()

                # Clear
                app.clear_results()
                await pilot.pause()

                # Check reset
                self.assertIn("Ready to roll", app.current_result_text)

        asyncio.run(run_test())

    def test_explosion_buttons_appear_on_tens(self):
        """Explosion decision buttons appear when natural 10s rolled in ask mode."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                explosion_buttons = app.query_one("#explosion_buttons_container")

                # Initial state - hidden
                initial_visible = 'visible' in explosion_buttons.classes

                # Roll multiple times to get 10s
                app.query_one("#dice_input").value = "20"
                app.query_one("#explode_select").value = "ask"

                for _ in range(5):
                    app.roll_dice()
                    await pilot.pause()

                    if app.pending_explosion:
                        # Buttons should be visible
                        self.assertIn('visible', explosion_buttons.classes)
                        return

                # If we got here, no 10s were rolled (unlikely but possible)
                # Just verify initial state was hidden
                self.assertFalse(initial_visible)

        asyncio.run(run_test())

    def test_mode_select_has_options(self):
        """Mode selector has all solver modes."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                mode_select = app.query_one("#mode_select")
                # Default should be exact
                self.assertEqual(mode_select.value, "exact")

        asyncio.run(run_test())

    def test_keyboard_shortcuts_defined(self):
        """App has keyboard shortcut bindings."""
        app = NexusRollerApp()
        # Check that bindings exist (actual key press testing is complex in pilot)
        self.assertTrue(hasattr(app, 'BINDINGS'))
        self.assertTrue(len(app.BINDINGS) > 0)


class TestTUIValidation(unittest.TestCase):
    """Input validation tests."""

    def test_valid_dice_count_accepted(self):
        """Valid dice count (5) works without error."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                app.query_one("#dice_input").value = "5"
                app.roll_dice()
                await pilot.pause()

                # Should have successful roll output
                self.assertIn("NEXUS ROLLER", app.current_result_text)

        asyncio.run(run_test())

    def test_validation_prevents_crash(self):
        """Invalid input doesn't crash the app."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Try various invalid inputs - should not crash
                for invalid in ["not_a_number", "0", "-5", "99999", ""]:
                    app.query_one("#dice_input").value = invalid
                    app.roll_dice()
                    await pilot.pause()
                    # If we got here without exception, validation worked
                    self.assertTrue(True)

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
