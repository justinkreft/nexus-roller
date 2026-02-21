"""
Terminal UI for nexus_roller using Textual.

Provides an interactive terminal interface for rolling dice and viewing results.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Button, Static, Input, Select, Label
from textual.binding import Binding
from textual.screen import Screen
from textual import events
import random

from .core import THRESHOLD, TUI_SOLVER_TIMEOUT_SEC, MAX_HISTORY_ENTRIES
from .dice import roll_d10, resolve_explosions
from .simulation import compute_result
from .formatters import color, C


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class RollHistoryEntry:
    """Single roll history record."""
    timestamp: str  # HH:MM:SS format
    dice_count: int
    mode: str
    explode_setting: str  # "ask", "y", "n"
    did_explode: bool
    pre_successes: int
    post_successes: Optional[int]  # None if no explosion
    total_dice_final: int


@dataclass
class SessionStats:
    """Aggregate session statistics."""
    total_rolls: int = 0
    total_explosions: int = 0
    total_successes: int = 0
    best_roll_successes: int = 0
    worst_roll_successes: int = 999
    mode_usage: dict = field(default_factory=dict)


class ResultDisplay(Container):
    """Widget to display dice roll results."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.border_title = "Results"

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Static("Ready to roll!\n\nEnter dice count and press Roll.", id="result_text")
        # Explosion decision buttons (hidden by default)
        with Horizontal(id="explosion_buttons_container"):
            yield Button("🔥 YES, EXPLODE!", variant="success", id="explode_yes_button")
            yield Button("❌ No, Skip", variant="default", id="explode_no_button")


class ControlPanel(Container):
    """Widget containing all controls for rolling dice."""

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Label("Dice Count:", classes="label")
        yield Input(placeholder="Enter number of dice (e.g., 10)", id="dice_input")

        yield Label("Solver Mode:", classes="label")
        yield Select(
            [
                ("Fast (Heuristic)", "fast"),
                ("Smart (Heuristic + Repair)", "smart"),
                ("Exact (Optimal with timeout)", "exact"),
                ("Strict (Exact only, no fallback)", "strict"),
            ],
            value="exact",
            id="mode_select"
        )

        yield Label("Explosions:", classes="label")
        yield Select(
            [
                ("Ask each time", "ask"),
                ("Always explode", "y"),
                ("Never explode", "n"),
            ],
            value="ask",
            id="explode_select"
        )

        yield Button("Roll Dice", variant="primary", id="roll_button", classes="button")
        yield Button("Clear", variant="default", id="clear_button", classes="button")


class HistoryPanel(Container):
    """Widget displaying session statistics and roll history."""

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        # Stats section at top
        yield Static("Session Stats\n─────────────\nNo rolls yet", id="stats_text")

        # Separator
        yield Static("─" * 48, id="stats_separator")

        # History section (scrollable)
        with ScrollableContainer(id="history_scroll"):
            yield Static("History\n───────\nNo rolls yet", id="history_text")


class BindingsFooter(Static):
    """Custom footer that displays keyboard shortcuts."""

    DEFAULT_CSS = """
    BindingsFooter {
        dock: bottom;
        height: 1;
        background: $panel;
        color: $text;
        text-style: bold;
    }
    """

    def on_mount(self) -> None:
        """Update footer with bindings when mounted."""
        # Get visible bindings from app
        bindings = [b for b in self.app.BINDINGS if b.show]

        # Format as footer text
        parts = []
        for binding in bindings:
            key = binding.key.upper()
            desc = binding.description
            parts.append(f"{key} {desc}")

        footer_text = "  ".join(parts)
        self.update(footer_text)


class HelpScreen(Screen):
    """Help screen showing keyboard shortcuts."""

    BINDINGS = [
        Binding("escape", "dismiss", "Close"),
        Binding("q", "dismiss", "Close"),
    ]

    def compose(self) -> ComposeResult:
        """Create help screen content."""
        help_text = """[bold cyan]╔═══════════════════════════════════╗[/]
[bold cyan]║     NEXUS ROLLER - SHORTCUTS      ║[/]
[bold cyan]╠═══════════════════════════════════╣[/]
[bold cyan]║[/]                                   [bold cyan]║[/]
[bold cyan]║[/]  [bold white]r[/]       Roll dice              [bold cyan]║[/]
[bold cyan]║[/]  [bold white]c[/]       Clear results          [bold cyan]║[/]
[bold cyan]║[/]  [bold white]s[/]       Toggle stats panel     [bold cyan]║[/]
[bold cyan]║[/]  [bold white]h / ?[/]   Show this help         [bold cyan]║[/]
[bold cyan]║[/]  [bold white]ESC[/]     Close help             [bold cyan]║[/]
[bold cyan]║[/]  [bold white]q[/]       Quit application       [bold cyan]║[/]
[bold cyan]║[/]                                   [bold cyan]║[/]
[bold cyan]╚═══════════════════════════════════╝[/]"""

        with Container(id="help_container"):
            yield Static(help_text, id="help_text")

    def action_dismiss(self) -> None:
        """Close the help screen."""
        self.app.pop_screen()


class NexusRollerApp(App):
    """Nexus Roller TUI Application."""

    SCREENS = {"help": HelpScreen}

    # Enable header and footer display
    TITLE = "Nexus Roller"
    SUB_TITLE = "d10 Success Optimizer"

    CSS = """
    Screen {
        background: $surface;
    }

    #main_container {
        height: 1fr;
        padding: 1 2;
        layout: horizontal;
    }

    #control_panel {
        width: 30;
        border: solid $primary;
        padding: 1 2;
        overflow-y: auto;
    }

    #result_display {
        width: 1fr;
        border: solid $accent;
        padding: 1 2;
        overflow-y: auto;
    }

    #history_panel {
        width: 50;
        border-left: solid $primary;
        padding: 1 2;
    }

    #history_panel.collapsed {
        width: 3;
        padding: 0;
    }

    #stats_text {
        height: auto;
        margin-bottom: 1;
    }

    #stats_separator {
        height: auto;
        margin-bottom: 1;
        color: $primary;
    }

    #history_scroll {
        height: 1fr;
        overflow-y: auto;
    }

    #history_text {
        height: auto;
    }

    .label {
        margin-top: 1;
        color: $text-muted;
    }

    Input {
        margin-bottom: 1;
    }

    Select {
        margin-bottom: 1;
    }

    .button {
        margin-top: 1;
        width: 100%;
    }

    #result_text {
        height: auto;
    }

    #explosion_buttons_container {
        display: none;
        height: auto;
        margin-top: 1;
        padding: 1;
        background: $panel;
        border: solid $warning;
    }

    #explosion_buttons_container.visible {
        display: block;
    }

    #explosion_buttons_container Button {
        width: 1fr;
    }

    /* Help screen styles */
    HelpScreen {
        align: center middle;
    }

    #help_container {
        width: 50;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 2;
    }

    #help_text {
        height: auto;
        text-align: center;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "roll", "Roll"),
        Binding("c", "clear", "Clear"),
        Binding("s", "toggle_stats", "Stats"),
        Binding("h", "help", "Help"),
        Binding("?", "help", "Help", show=False),  # Works but not shown in footer
    ]

    def __init__(self):
        super().__init__()
        self.rng = random.Random()
        # State for pending explosion decision
        self.pending_explosion = None  # Stores (initial_sorted, pre_result, mode, threshold)
        self.current_result_text = ""  # Track current result text for appending
        # Session tracking
        self.history: List[RollHistoryEntry] = []
        self.stats: SessionStats = SessionStats()
        self.stats_panel_visible: bool = True

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header(show_clock=False)
        with Horizontal(id="main_container"):
            yield ControlPanel(id="control_panel")
            yield ResultDisplay(id="result_display")
            yield HistoryPanel(id="history_panel")
        yield BindingsFooter()

    def on_mount(self) -> None:
        """Focus dice input on startup."""
        self.query_one("#dice_input").focus()

    def action_roll(self) -> None:
        """Handle roll action (keyboard shortcut)."""
        self.query_one("#roll_button").press()

    def action_clear(self) -> None:
        """Handle clear action (keyboard shortcut)."""
        self.query_one("#clear_button").press()

    def action_toggle_stats(self) -> None:
        """Toggle the stats/history panel visibility."""
        history_panel = self.query_one("#history_panel")
        self.stats_panel_visible = not self.stats_panel_visible
        if self.stats_panel_visible:
            history_panel.remove_class("collapsed")
        else:
            history_panel.add_class("collapsed")

    def action_help(self) -> None:
        """Show the help screen."""
        self.push_screen("help")

    def _record_roll(
        self,
        dice_count: int,
        mode: str,
        explode_setting: str,
        did_explode: bool,
        pre_successes: int,
        post_successes: Optional[int],
        total_dice_final: int
    ) -> None:
        """Record a roll in history and update statistics."""
        # Create history entry
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = RollHistoryEntry(
            timestamp=timestamp,
            dice_count=dice_count,
            mode=mode,
            explode_setting=explode_setting,
            did_explode=did_explode,
            pre_successes=pre_successes,
            post_successes=post_successes,
            total_dice_final=total_dice_final
        )

        # Keep only last 100 entries
        self.history.append(entry)
        if len(self.history) > MAX_HISTORY_ENTRIES:
            self.history = self.history[-MAX_HISTORY_ENTRIES:]

        # Update statistics
        self.stats.total_rolls += 1
        if did_explode:
            self.stats.total_explosions += 1

        # Use post-explosion successes if available, otherwise pre-explosion
        final_successes = post_successes if post_successes is not None else pre_successes
        self.stats.total_successes += final_successes

        if final_successes > self.stats.best_roll_successes:
            self.stats.best_roll_successes = final_successes
        if final_successes < self.stats.worst_roll_successes:
            self.stats.worst_roll_successes = final_successes

        # Track mode usage
        self.stats.mode_usage[mode] = self.stats.mode_usage.get(mode, 0) + 1

        # Update display
        self._update_stats_display()
        self._update_history_display()

    def _update_stats_display(self) -> None:
        """Update the statistics display."""
        if self.stats.total_rolls == 0:
            stats_text = "Session Stats\n─────────────\nNo rolls yet"
        else:
            avg_success = self.stats.total_successes / self.stats.total_rolls
            explosion_pct = (self.stats.total_explosions / self.stats.total_rolls) * 100

            stats_lines = []
            stats_lines.append("[bold cyan]Session Stats[/]")
            stats_lines.append("─────────────")
            stats_lines.append(f"[bold]Rolls:[/] [yellow]{self.stats.total_rolls}[/]")
            stats_lines.append(f"[bold]Avg Success:[/] [green]{avg_success:.1f}[/]")
            stats_lines.append(f"[bold]Best:[/] [green]{self.stats.best_roll_successes}[/]  [bold]Worst:[/] [red]{self.stats.worst_roll_successes}[/]")
            stats_lines.append(f"[bold]Explosions:[/] [magenta]{explosion_pct:.0f}%[/] ({self.stats.total_explosions}/{self.stats.total_rolls})")

            stats_text = "\n".join(stats_lines)

        self.query_one("#stats_text", Static).update(stats_text)

    def _update_history_display(self) -> None:
        """Update the history display."""
        if not self.history:
            history_text = "History\n───────\nNo rolls yet"
        else:
            history_lines = []
            history_lines.append("[bold cyan]History[/]")
            history_lines.append("───────")

            # Show last 20 rolls in reverse chronological order
            recent = list(reversed(self.history[-20:]))
            for entry in recent:
                mode_short = entry.mode[0].upper()  # F, S, E, or St

                if entry.did_explode and entry.post_successes is not None:
                    # Show both pre and post explosion successes
                    success_str = f"{entry.pre_successes}s+{entry.post_successes - entry.pre_successes}"
                    explode_indicator = "[magenta]💥[/]"
                else:
                    success_str = f"{entry.pre_successes}s"
                    explode_indicator = ""

                history_lines.append(
                    f"[dim]{entry.timestamp}[/] [yellow]{entry.dice_count}d[/] → "
                    f"[green]{success_str}[/] [dim]({mode_short})[/] {explode_indicator}"
                )

            history_text = "\n".join(history_lines)

        self.query_one("#history_text", Static).update(history_text)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "roll_button":
            self.roll_dice()
        elif event.button.id == "clear_button":
            self.clear_results()
        elif event.button.id == "explode_yes_button":
            self.handle_explosion_decision(True)
        elif event.button.id == "explode_no_button":
            self.handle_explosion_decision(False)

    def clear_results(self) -> None:
        """Clear the result display."""
        result_text = self.query_one("#result_text", Static)
        self.current_result_text = "Ready to roll!\n\nEnter dice count and press Roll."
        result_text.update(self.current_result_text)
        # Hide explosion buttons
        self.query_one("#explosion_buttons_container").remove_class("visible")
        self.pending_explosion = None

    def roll_dice(self) -> None:
        """Execute dice roll based on current settings."""
        # Get inputs
        dice_input = self.query_one("#dice_input", Input)
        mode_select = self.query_one("#mode_select", Select)
        explode_select = self.query_one("#explode_select", Select)
        result_text = self.query_one("#result_text", Static)

        # Validate dice count
        try:
            n = int(dice_input.value)
            if n <= 0:
                result_text.update("[red]Error: Dice count must be > 0[/]")
                return
            if n > 10000:
                result_text.update("[red]Error: Dice count must be <= 10000[/]")
                return
        except ValueError:
            result_text.update("[red]Error: Please enter a valid number for dice count[/]")
            return

        # Get settings
        mode = mode_select.value
        explode_mode = explode_select.value
        threshold = THRESHOLD  # Always use default threshold (10) in TUI

        # Roll initial dice
        initial = roll_d10(n, self.rng)
        initial_sorted = sorted(initial, reverse=True)

        # Compute pre-explosion result
        pre_result = compute_result(
            initial_sorted,
            exploded=False,
            timeout_sec=TUI_SOLVER_TIMEOUT_SEC,
            mode=mode,
            threshold=threshold
        )

        # Build result text
        output_lines = []
        output_lines.append(f"[bold cyan]{'=' * 60}[/]")
        output_lines.append(f"[bold cyan]NEXUS ROLLER — PRE-EXPLOSION[/]")
        output_lines.append(f"[bold cyan]{'=' * 60}[/]")
        output_lines.append("")

        # Explosion status
        output_lines.append("[dim]⦿ EXPLOSIONS: OFF[/]")

        # Solver status
        if mode == "fast":
            output_lines.append("[cyan]⚡ Fast mode: heuristic solver[/]")
        elif mode == "smart":
            output_lines.append("[cyan]🔧 Smart mode: heuristic + repair pass[/]")
        elif mode == "strict":
            output_lines.append("[green]✓ Strict mode: exact solver[/]")
        elif mode == "exact":
            if pre_result.used_exact_solver:
                output_lines.append("[green]✓ Exact solver: finished[/]")
            elif pre_result.timed_out:
                output_lines.append("[bold magenta]⏱ Exact solver: timed out → heuristic fallback[/]")
            else:
                output_lines.append("[magenta]ⓘ Exact mode: pool too large, using heuristic[/]")
        output_lines.append("")

        # Dice pool with legend
        output_lines.append(f"[bold blue]Dice Pool:[/]")
        output_lines.append(f"  {self.format_dice_pool(initial_sorted)}")
        output_lines.append(f"  Legend: [bold yellow]10[/]  [cyan]other[/]")
        output_lines.append("")

        # Totals section
        output_lines.append(f"[bold blue]Totals:[/]")
        output_lines.append(f"  Total Dice: [yellow]{len(initial_sorted)}[/]")
        output_lines.append(f"  Sum of Dice: [yellow]{pre_result.total_sum}[/]")
        output_lines.append(f"  Max Successes Possible: [yellow]{pre_result.max_success_bound}[/]")
        output_lines.append(f"  Overfill (wasted pips): [cyan]{pre_result.overfill}[/]")

        # Status
        if pre_result.verified_optimal:
            if len(pre_result.successes) == pre_result.max_success_bound:
                output_lines.append(f"  Status: [bold green]OPTIMAL (hit theoretical ceiling)[/]")
            else:
                output_lines.append(f"  Status: [bold green]OPTIMAL (verified by solver)[/]")
        else:
            output_lines.append(f"  Status: [bold magenta]Optimality not guaranteed (below ceiling)[/]")
        output_lines.append("")

        # Success Meter
        achieved = len(pre_result.successes)
        maxb = pre_result.max_success_bound
        meter_width = 22
        filled = int(round((achieved / maxb) * meter_width)) if maxb > 0 else 0
        filled = max(0, min(meter_width, filled))
        meter = "█" * filled + "░" * (meter_width - filled)
        output_lines.append(f"[bold green]Success Meter:[/]")
        output_lines.append(f"  [green]{meter}[/]  [bold green]{achieved}[/] / [yellow]{maxb}[/]")
        output_lines.append("")

        # Successes
        output_lines.append(f"[bold green]Successes ({len(pre_result.successes)}):[/]")
        for idx, group in enumerate(pre_result.successes, 1):
            output_lines.append(f"  [green]#{idx:02d}[/] {group}  (sum=[green]{sum(group)}[/])")
        output_lines.append("")

        # Remainders
        output_lines.append(f"[bold red]Remainders:[/]")
        output_lines.append(f"  [red]{pre_result.remainders}[/]")
        output_lines.append(f"  Remainder Dice Count: [bold red]{len(pre_result.remainders)}[/]")

        # Handle explosions
        tens = initial_sorted.count(10)
        if tens > 0 and explode_mode != "n":
            # For "ask" mode in TUI, show explosion decision buttons
            if explode_mode == "ask":
                output_lines.append("")
                output_lines.append(f"[bold yellow]{'=' * 60}[/]")
                output_lines.append(f"[bold yellow]⚠ Natural 10s detected: {tens}[/]")
                output_lines.append(f"[bold yellow]   Click a button below to decide![/]")
                output_lines.append(f"[bold yellow]{'=' * 60}[/]")

                # Store pending explosion state (also store dice_count and explode_mode for history)
                self.pending_explosion = (initial_sorted, pre_result, mode, threshold, n, explode_mode)

                # Show explosion decision buttons
                self.query_one("#explosion_buttons_container").add_class("visible")

                # Display pre-explosion results and stop here
                self.current_result_text = "\n".join(output_lines)
                result_text.update(self.current_result_text)
                return
            else:
                should_explode = True

            if should_explode:
                output_lines.append("")
                output_lines.append(f"[bold magenta]💥 EXPLOSIONS![/]")
                output_lines.append(f"  Natural 10s: {tens}")

                explosion_rolls = resolve_explosions(initial_sorted, self.rng)
                final_pool = list(initial_sorted)
                final_pool.extend(explosion_rolls)
                final_sorted = sorted(final_pool, reverse=True)

                post_result = compute_result(
                    final_sorted,
                    exploded=True,
                    explosion_rolls=explosion_rolls,
                    timeout_sec=TUI_SOLVER_TIMEOUT_SEC,
                    mode=mode,
                    threshold=threshold
                )

                output_lines.append("")
                output_lines.append(f"[bold cyan]{'=' * 60}[/]")
                output_lines.append(f"[bold cyan]NEXUS ROLLER — POST-EXPLOSION[/]")
                output_lines.append(f"[bold cyan]{'=' * 60}[/]")
                output_lines.append("")

                output_lines.append(f"[bold magenta]Explosion Rolls:[/]")
                output_lines.append(f"  [magenta]{sorted(explosion_rolls, reverse=True)}[/]")
                output_lines.append("")

                output_lines.append(f"[bold blue]Dice Pool:[/]")
                output_lines.append(f"  {self.format_dice_pool(final_sorted, explosion_rolls)}")
                output_lines.append(f"  Legend: [cyan]original[/]  [bold yellow]10[/]  [bold magenta]exploded[/]")
                output_lines.append("")

                # Totals section
                output_lines.append(f"[bold blue]Totals:[/]")
                output_lines.append(f"  Total Dice: [yellow]{len(final_sorted)}[/]")
                output_lines.append(f"  Sum of Dice: [yellow]{post_result.total_sum}[/]")
                output_lines.append(f"  Max Successes Possible: [yellow]{post_result.max_success_bound}[/]")
                output_lines.append(f"  Overfill (wasted pips): [cyan]{post_result.overfill}[/]")

                # Status
                if post_result.verified_optimal:
                    if len(post_result.successes) == post_result.max_success_bound:
                        output_lines.append(f"  Status: [bold green]OPTIMAL (hit theoretical ceiling)[/]")
                    else:
                        output_lines.append(f"  Status: [bold green]OPTIMAL (verified by solver)[/]")
                else:
                    output_lines.append(f"  Status: [bold magenta]Optimality not guaranteed (below ceiling)[/]")
                output_lines.append("")

                # Success Meter
                achieved = len(post_result.successes)
                maxb = post_result.max_success_bound
                meter_width = 22
                filled = int(round((achieved / maxb) * meter_width)) if maxb > 0 else 0
                filled = max(0, min(meter_width, filled))
                meter = "█" * filled + "░" * (meter_width - filled)
                output_lines.append(f"[bold green]Success Meter:[/]")
                output_lines.append(f"  [green]{meter}[/]  [bold green]{achieved}[/] / [yellow]{maxb}[/]")
                output_lines.append("")

                output_lines.append(f"[bold green]Successes ({len(post_result.successes)}):[/]")
                for idx, group in enumerate(post_result.successes, 1):
                    output_lines.append(f"  [green]#{idx:02d}[/] {group}  (sum=[green]{sum(group)}[/])")
                output_lines.append("")

                output_lines.append(f"[bold red]Remainders:[/]")
                output_lines.append(f"  [red]{post_result.remainders}[/]")
                output_lines.append(f"  Remainder Dice Count: [bold red]{len(post_result.remainders)}[/]")

                # Record the roll with explosion
                self._record_roll(
                    dice_count=n,
                    mode=mode,
                    explode_setting=explode_mode,
                    did_explode=True,
                    pre_successes=len(pre_result.successes),
                    post_successes=len(post_result.successes),
                    total_dice_final=len(final_sorted)
                )
        else:
            # No explosions - record the roll
            self._record_roll(
                dice_count=n,
                mode=mode,
                explode_setting=explode_mode,
                did_explode=False,
                pre_successes=len(pre_result.successes),
                post_successes=None,
                total_dice_final=len(initial_sorted)
            )

        self.current_result_text = "\n".join(output_lines)
        result_text.update(self.current_result_text)

    def handle_explosion_decision(self, should_explode: bool) -> None:
        """Handle user's decision about explosions."""
        # Hide explosion buttons
        self.query_one("#explosion_buttons_container").remove_class("visible")

        if not self.pending_explosion:
            return

        initial_sorted, pre_result, mode, threshold, dice_count, explode_mode = self.pending_explosion
        result_text = self.query_one("#result_text", Static)

        if not should_explode:
            # User chose not to explode - just show final message
            self.current_result_text += "\n\n[bold]No explosions performed.[/]"
            result_text.update(self.current_result_text)

            # Record the roll without explosion
            self._record_roll(
                dice_count=dice_count,
                mode=mode,
                explode_setting=explode_mode,
                did_explode=False,
                pre_successes=len(pre_result.successes),
                post_successes=None,
                total_dice_final=len(initial_sorted)
            )

            self.pending_explosion = None
            return

        # User chose to explode - perform explosions
        explosion_rolls = resolve_explosions(initial_sorted, self.rng)
        final_pool = list(initial_sorted)
        final_pool.extend(explosion_rolls)
        final_sorted = sorted(final_pool, reverse=True)

        post_result = compute_result(
            final_sorted,
            exploded=True,
            explosion_rolls=explosion_rolls,
            timeout_sec=TUI_SOLVER_TIMEOUT_SEC,
            mode=mode,
            threshold=threshold
        )

        # Build post-explosion output
        output_lines = []
        output_lines.append("")
        output_lines.append(f"[bold cyan]{'=' * 60}[/]")
        output_lines.append(f"[bold cyan]NEXUS ROLLER — POST-EXPLOSION[/]")
        output_lines.append(f"[bold cyan]{'=' * 60}[/]")
        output_lines.append("")

        output_lines.append(f"[bold magenta]Explosion Rolls:[/]")
        output_lines.append(f"  [magenta]{sorted(explosion_rolls, reverse=True)}[/]")
        output_lines.append("")

        output_lines.append(f"[bold blue]Dice Pool:[/]")
        output_lines.append(f"  {self.format_dice_pool(final_sorted, explosion_rolls)}")
        output_lines.append(f"  Legend: [cyan]original[/]  [bold yellow]10[/]  [bold magenta]exploded[/]")
        output_lines.append("")

        # Totals section
        output_lines.append(f"[bold blue]Totals:[/]")
        output_lines.append(f"  Total Dice: [yellow]{len(final_sorted)}[/]")
        output_lines.append(f"  Sum of Dice: [yellow]{post_result.total_sum}[/]")
        output_lines.append(f"  Max Successes Possible: [yellow]{post_result.max_success_bound}[/]")
        output_lines.append(f"  Overfill (wasted pips): [cyan]{post_result.overfill}[/]")

        # Status
        if post_result.verified_optimal:
            if len(post_result.successes) == post_result.max_success_bound:
                output_lines.append(f"  Status: [bold green]OPTIMAL (hit theoretical ceiling)[/]")
            else:
                output_lines.append(f"  Status: [bold green]OPTIMAL (verified by solver)[/]")
        else:
            output_lines.append(f"  Status: [bold magenta]Optimality not guaranteed (below ceiling)[/]")
        output_lines.append("")

        # Success Meter
        achieved = len(post_result.successes)
        maxb = post_result.max_success_bound
        meter_width = 22
        filled = int(round((achieved / maxb) * meter_width)) if maxb > 0 else 0
        filled = max(0, min(meter_width, filled))
        meter = "█" * filled + "░" * (meter_width - filled)
        output_lines.append(f"[bold green]Success Meter:[/]")
        output_lines.append(f"  [green]{meter}[/]  [bold green]{achieved}[/] / [yellow]{maxb}[/]")
        output_lines.append("")

        output_lines.append(f"[bold green]Successes ({len(post_result.successes)}):[/]")
        for idx, group in enumerate(post_result.successes, 1):
            output_lines.append(f"  [green]#{idx:02d}[/] {group}  (sum=[green]{sum(group)}[/])")
        output_lines.append("")

        output_lines.append(f"[bold red]Remainders:[/]")
        output_lines.append(f"  [red]{post_result.remainders}[/]")
        output_lines.append(f"  Remainder Dice Count: [bold red]{len(post_result.remainders)}[/]")

        # Append to existing display
        self.current_result_text += "\n" + "\n".join(output_lines)
        result_text.update(self.current_result_text)

        # Record the roll with explosion
        self._record_roll(
            dice_count=dice_count,
            mode=mode,
            explode_setting=explode_mode,
            did_explode=True,
            pre_successes=len(pre_result.successes),
            post_successes=len(post_result.successes),
            total_dice_final=len(final_sorted)
        )

        self.pending_explosion = None

    def format_dice_pool(self, pool, explosions=None):
        """Format dice pool with color coding using Rich markup."""
        if explosions is None:
            explosions = []

        explosion_counts = {}
        for val in explosions:
            explosion_counts[val] = explosion_counts.get(val, 0) + 1

        parts = []
        for idx, val in enumerate(pool):
            is_exploded = explosion_counts.get(val, 0) > 0
            if is_exploded:
                explosion_counts[val] -= 1
                parts.append(f"[bold magenta]{val}[/]")
            elif val == 10:
                parts.append(f"[bold yellow]{val}[/]")
            else:
                parts.append(f"[cyan]{val}[/]")

        # Build without literal brackets that conflict with markup
        return ", ".join(parts)


def run_tui():
    """Launch the TUI application."""
    app = NexusRollerApp()
    app.run()


if __name__ == "__main__":
    run_tui()
