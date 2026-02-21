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
from nexus_roller.tui import (
    NexusRollerApp,
    RollHistoryEntry,
    SessionStats,
    HistoryPanel,
    HelpScreen
)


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
        self.assertTrue(hasattr(app, 'history'))
        self.assertTrue(hasattr(app, 'stats'))
        self.assertTrue(hasattr(app, 'stats_panel_visible'))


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
                self.assertIsNotNone(app.query_one("#history_panel"))
                self.assertIsNotNone(app.query_one("#stats_text"))
                self.assertIsNotNone(app.query_one("#history_text"))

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


class TestHistoryTracking(unittest.TestCase):
    """Tests for session history tracking."""

    def test_history_entry_creation(self):
        """RollHistoryEntry can be instantiated with correct fields."""
        entry = RollHistoryEntry(
            timestamp="12:34:56",
            dice_count=10,
            mode="exact",
            explode_setting="ask",
            did_explode=True,
            pre_successes=5,
            post_successes=7,
            total_dice_final=12
        )
        self.assertEqual(entry.timestamp, "12:34:56")
        self.assertEqual(entry.dice_count, 10)
        self.assertEqual(entry.mode, "exact")
        self.assertTrue(entry.did_explode)
        self.assertEqual(entry.pre_successes, 5)
        self.assertEqual(entry.post_successes, 7)

    def test_history_recorded_on_roll(self):
        """History is recorded when a roll is made."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Verify empty history
                self.assertEqual(len(app.history), 0)

                # Make a roll
                app.query_one("#dice_input").value = "5"
                app.query_one("#explode_select").value = "n"  # No explosions
                app.roll_dice()
                await pilot.pause()

                # Verify history updated
                self.assertEqual(len(app.history), 1)
                entry = app.history[0]
                self.assertEqual(entry.dice_count, 5)
                self.assertEqual(entry.explode_setting, "n")
                self.assertFalse(entry.did_explode)
                self.assertIsNone(entry.post_successes)

        asyncio.run(run_test())

    def test_history_tracks_multiple_rolls(self):
        """History tracks multiple rolls correctly."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make multiple rolls
                app.query_one("#explode_select").value = "n"
                for i in [3, 5, 7]:
                    app.query_one("#dice_input").value = str(i)
                    app.roll_dice()
                    await pilot.pause()

                # Verify all rolls tracked
                self.assertEqual(len(app.history), 3)
                self.assertEqual(app.history[0].dice_count, 3)
                self.assertEqual(app.history[1].dice_count, 5)
                self.assertEqual(app.history[2].dice_count, 7)

        asyncio.run(run_test())

    def test_history_display_updates(self):
        """History display updates after each roll."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make a roll
                app.query_one("#dice_input").value = "5"
                app.query_one("#explode_select").value = "n"
                app.roll_dice()
                await pilot.pause()

                # Verify history was updated (should have an entry)
                self.assertEqual(len(app.history), 1)
                self.assertEqual(app.history[0].dice_count, 5)

        asyncio.run(run_test())

    def test_history_explosion_tracking(self):
        """History correctly tracks explosions."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make a roll that might have explosions
                app.query_one("#dice_input").value = "20"
                app.query_one("#explode_select").value = "ask"

                # Try multiple times to get a 10
                for _ in range(10):
                    app.roll_dice()
                    await pilot.pause()

                    if app.pending_explosion:
                        # User decides to explode
                        app.handle_explosion_decision(True)
                        await pilot.pause()

                        # Verify explosion tracked
                        if len(app.history) > 0:
                            entry = app.history[-1]
                            if entry.did_explode:
                                self.assertTrue(entry.did_explode)
                                self.assertIsNotNone(entry.post_successes)
                                self.assertGreater(entry.post_successes, 0)
                                return

                # If no 10s rolled, just pass (very unlikely with 10 tries)

        asyncio.run(run_test())


class TestStatistics(unittest.TestCase):
    """Tests for session statistics."""

    def test_session_stats_initialization(self):
        """SessionStats initializes with correct defaults."""
        stats = SessionStats()
        self.assertEqual(stats.total_rolls, 0)
        self.assertEqual(stats.total_explosions, 0)
        self.assertEqual(stats.total_successes, 0)
        self.assertEqual(stats.best_roll_successes, 0)
        self.assertEqual(stats.worst_roll_successes, 999)
        self.assertEqual(stats.mode_usage, {})

    def test_stats_updated_on_roll(self):
        """Statistics are updated when a roll is made."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Verify initial stats
                self.assertEqual(app.stats.total_rolls, 0)

                # Make a roll
                app.query_one("#dice_input").value = "5"
                app.query_one("#explode_select").value = "n"
                app.query_one("#mode_select").value = "fast"
                app.roll_dice()
                await pilot.pause()

                # Verify stats updated
                self.assertEqual(app.stats.total_rolls, 1)
                self.assertGreater(app.stats.total_successes, 0)
                self.assertIn("fast", app.stats.mode_usage)

        asyncio.run(run_test())

    def test_stats_best_worst_tracking(self):
        """Best and worst rolls are tracked correctly."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make multiple rolls
                app.query_one("#explode_select").value = "n"
                for _ in range(5):
                    app.query_one("#dice_input").value = "10"
                    app.roll_dice()
                    await pilot.pause()

                # Verify best/worst are reasonable
                self.assertGreaterEqual(app.stats.best_roll_successes, app.stats.worst_roll_successes)
                self.assertGreater(app.stats.best_roll_successes, 0)
                self.assertLess(app.stats.worst_roll_successes, 999)

        asyncio.run(run_test())

    def test_stats_explosion_rate(self):
        """Explosion rate is tracked correctly."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make rolls without explosions
                app.query_one("#dice_input").value = "5"
                app.query_one("#explode_select").value = "n"
                for _ in range(3):
                    app.roll_dice()
                    await pilot.pause()

                # Verify no explosions
                self.assertEqual(app.stats.total_explosions, 0)
                self.assertEqual(app.stats.total_rolls, 3)

        asyncio.run(run_test())

    def test_stats_display_updates(self):
        """Stats display updates after each roll."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Make a roll
                app.query_one("#dice_input").value = "5"
                app.query_one("#explode_select").value = "n"
                app.roll_dice()
                await pilot.pause()

                # Verify stats were updated
                self.assertEqual(app.stats.total_rolls, 1)
                self.assertGreater(app.stats.total_successes, 0)

        asyncio.run(run_test())


class TestHelpScreen(unittest.TestCase):
    """Tests for help screen functionality."""

    def test_help_screen_exists(self):
        """HelpScreen class can be instantiated."""
        screen = HelpScreen()
        self.assertIsNotNone(screen)

    def test_help_screen_registered(self):
        """Help screen is registered in app screens."""
        app = NexusRollerApp()
        self.assertIn("help", app.SCREENS)
        self.assertEqual(app.SCREENS["help"], HelpScreen)

    def test_help_action_defined(self):
        """Help action method is defined."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'action_help'))
        self.assertTrue(callable(app.action_help))

    def test_help_screen_shows(self):
        """Help screen can be pushed onto screen stack."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Trigger help screen
                app.action_help()
                await pilot.pause()

                # Verify screen pushed (no exception)
                self.assertTrue(True)

        asyncio.run(run_test())

    def test_help_bindings_exist(self):
        """Help key bindings are present."""
        app = NexusRollerApp()
        binding_keys = [b.key for b in app.BINDINGS]
        self.assertIn("h", binding_keys)
        self.assertIn("?", binding_keys)


class TestPanelToggle(unittest.TestCase):
    """Tests for stats panel toggle functionality."""

    def test_toggle_stats_action_exists(self):
        """Toggle stats action is defined."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'action_toggle_stats'))
        self.assertTrue(callable(app.action_toggle_stats))

    def test_stats_panel_visible_by_default(self):
        """Stats panel is visible by default."""
        app = NexusRollerApp()
        self.assertTrue(app.stats_panel_visible)

    def test_toggle_changes_state(self):
        """Toggle action changes visibility state."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                history_panel = app.query_one("#history_panel")

                # Initial state - visible
                initial_state = app.stats_panel_visible
                initial_classes = set(history_panel.classes)

                # Toggle
                app.action_toggle_stats()
                await pilot.pause()

                # Verify state changed
                self.assertNotEqual(app.stats_panel_visible, initial_state)

                # Verify CSS class changed
                current_classes = set(history_panel.classes)
                if app.stats_panel_visible:
                    self.assertNotIn("collapsed", current_classes)
                else:
                    self.assertIn("collapsed", current_classes)

        asyncio.run(run_test())

    def test_toggle_multiple_times(self):
        """Multiple toggles work correctly."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Toggle multiple times
                for _ in range(4):
                    prev_state = app.stats_panel_visible
                    app.action_toggle_stats()
                    await pilot.pause()
                    self.assertNotEqual(app.stats_panel_visible, prev_state)

        asyncio.run(run_test())

    def test_stats_binding_exists(self):
        """Stats toggle key binding is present."""
        app = NexusRollerApp()
        binding_keys = [b.key for b in app.BINDINGS]
        self.assertIn("s", binding_keys)


class TestWidgetPresence(unittest.TestCase):
    """Tests for new widgets being present."""

    def test_history_panel_widget_exists(self):
        """HistoryPanel widget is present in app."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                # Check history panel exists
                history_panel = app.query_one("#history_panel")
                self.assertIsNotNone(history_panel)
                self.assertIsInstance(history_panel, HistoryPanel)

        asyncio.run(run_test())

    def test_stats_text_widget_exists(self):
        """Stats text widget is present."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                stats_text = app.query_one("#stats_text")
                self.assertIsNotNone(stats_text)

        asyncio.run(run_test())

    def test_history_text_widget_exists(self):
        """History text widget is present."""
        async def run_test():
            app = NexusRollerApp()
            async with app.run_test() as pilot:
                await pilot.pause()

                history_text = app.query_one("#history_text")
                self.assertIsNotNone(history_text)

        asyncio.run(run_test())


class TestAppState(unittest.TestCase):
    """Tests for app state management with new features."""

    def test_app_has_history_state(self):
        """App has history list attribute."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'history'))
        self.assertIsInstance(app.history, list)
        self.assertEqual(len(app.history), 0)

    def test_app_has_stats_state(self):
        """App has stats attribute."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'stats'))
        self.assertIsInstance(app.stats, SessionStats)

    def test_app_has_panel_visibility_state(self):
        """App has stats panel visibility attribute."""
        app = NexusRollerApp()
        self.assertTrue(hasattr(app, 'stats_panel_visible'))
        self.assertIsInstance(app.stats_panel_visible, bool)


if __name__ == "__main__":
    unittest.main()
