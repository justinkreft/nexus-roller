"""
Terminal UI for nexus_roller using Textual.

Provides an interactive terminal interface for rolling dice and viewing results.
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Button, Static, Input, Select, Label
from textual.binding import Binding
from textual import events
import random

from .core import THRESHOLD
from .dice import roll_d10, resolve_explosions
from .simulation import compute_result
from .formatters import color, C


class ResultDisplay(Static):
    """Widget to display dice roll results."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.border_title = "Results"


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

        yield Label("Threshold:", classes="label")
        yield Input(
            value=str(THRESHOLD),
            placeholder="Success threshold (default: 10)",
            id="threshold_input"
        )

        with Horizontal(classes="buttons"):
            yield Button("Roll Dice", variant="primary", id="roll_button")
            yield Button("Clear", variant="default", id="clear_button")

        # Explosion decision buttons (hidden by default)
        with Horizontal(classes="explosion_buttons", id="explosion_decision"):
            yield Static("[bold yellow]Explode natural 10s?[/]", id="explosion_prompt")
            yield Button("Yes, Explode!", variant="success", id="explode_yes_button")
            yield Button("No, Skip", variant="default", id="explode_no_button")


class NexusRollerApp(App):
    """Nexus Roller TUI Application."""

    CSS = """
    Screen {
        background: $surface;
    }

    #main_container {
        height: 100%;
        padding: 1 2;
    }

    #control_panel {
        width: 40;
        height: 100%;
        border: solid $primary;
        padding: 1 2;
        overflow-y: auto;
    }

    #result_display {
        height: 100%;
        border: solid $accent;
        padding: 1 2;
        overflow-y: auto;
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

    .buttons {
        margin-top: 1;
        height: auto;
    }

    Button {
        margin-right: 1;
    }

    #explosion_decision {
        display: none;
        margin-top: 1;
        height: auto;
    }

    #explosion_decision.visible {
        display: block;
    }

    #explosion_prompt {
        margin-right: 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "roll", "Roll"),
        Binding("c", "clear", "Clear"),
    ]

    def __init__(self):
        super().__init__()
        self.rng = random.Random()
        # State for pending explosion decision
        self.pending_explosion = None  # Stores (initial_sorted, pre_result, mode, threshold)

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()

        with Horizontal(id="main_container"):
            yield ControlPanel(id="control_panel")
            yield ResultDisplay("Ready to roll!\n\nEnter dice count and press Roll.", id="result_display")

        yield Footer()

    def on_mount(self) -> None:
        """Focus dice input on startup."""
        self.query_one("#dice_input").focus()

    def action_roll(self) -> None:
        """Handle roll action (keyboard shortcut)."""
        self.query_one("#roll_button").press()

    def action_clear(self) -> None:
        """Handle clear action (keyboard shortcut)."""
        self.query_one("#clear_button").press()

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
        result_display = self.query_one("#result_display", ResultDisplay)
        result_display.update("Ready to roll!\n\nEnter dice count and press Roll.")
        # Hide explosion buttons
        self.query_one("#explosion_decision").remove_class("visible")
        self.pending_explosion = None

    def roll_dice(self) -> None:
        """Execute dice roll based on current settings."""
        # Get inputs
        dice_input = self.query_one("#dice_input", Input)
        mode_select = self.query_one("#mode_select", Select)
        explode_select = self.query_one("#explode_select", Select)
        threshold_input = self.query_one("#threshold_input", Input)
        result_display = self.query_one("#result_display", ResultDisplay)

        # Validate dice count
        try:
            n = int(dice_input.value)
            if n <= 0:
                result_display.update("[red]Error: Dice count must be > 0[/]")
                return
            if n > 10000:
                result_display.update("[red]Error: Dice count must be <= 10000[/]")
                return
        except ValueError:
            result_display.update("[red]Error: Please enter a valid number for dice count[/]")
            return

        # Validate threshold
        try:
            threshold = int(threshold_input.value)
            if threshold < 1 or threshold > 100:
                result_display.update("[red]Error: Threshold must be between 1 and 100[/]")
                return
        except ValueError:
            result_display.update("[red]Error: Please enter a valid threshold[/]")
            return

        # Get settings
        mode = mode_select.value
        explode_mode = explode_select.value

        # Roll initial dice
        initial = roll_d10(n, self.rng)
        initial_sorted = sorted(initial, reverse=True)

        # Compute pre-explosion result
        pre_result = compute_result(
            initial_sorted,
            exploded=False,
            timeout_sec=0.75,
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
        if threshold != 10:
            output_lines.append(f"  Threshold: [cyan]{threshold}[/]")
        output_lines.append(f"  Max Success Boundary (floor(total/{threshold})): [yellow]{pre_result.max_success_bound}[/]")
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
                output_lines.append(f"[bold yellow]{'=' * 60}[/]")
                output_lines.append("")
                output_lines.append(f"[bold magenta]Look at the CONTROL PANEL (left side)[/]")
                output_lines.append(f"[bold magenta]Scroll down to see explosion buttons:[/]")
                output_lines.append(f"[bold magenta]  • 'Yes, Explode!' button[/]")
                output_lines.append(f"[bold magenta]  • 'No, Skip' button[/]")
                output_lines.append("")
                output_lines.append(f"[yellow]Scroll in the left panel if you don't see them![/]")

                # Store pending explosion state
                self.pending_explosion = (initial_sorted, pre_result, mode, threshold)

                # Show explosion decision buttons
                self.query_one("#explosion_decision").add_class("visible")

                # Display pre-explosion results and stop here
                result_display.update("\n".join(output_lines))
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
                    timeout_sec=0.75,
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
                if threshold != 10:
                    output_lines.append(f"  Threshold: [cyan]{threshold}[/]")
                output_lines.append(f"  Max Success Boundary (floor(total/{threshold})): [yellow]{post_result.max_success_bound}[/]")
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

        result_display.update("\n".join(output_lines))

    def handle_explosion_decision(self, should_explode: bool) -> None:
        """Handle user's decision about explosions."""
        # Hide explosion buttons
        self.query_one("#explosion_decision").remove_class("visible")

        if not self.pending_explosion:
            return

        initial_sorted, pre_result, mode, threshold = self.pending_explosion
        result_display = self.query_one("#result_display", ResultDisplay)

        if not should_explode:
            # User chose not to explode - just show final message
            current_text = result_display.renderable
            result_display.update(str(current_text) + "\n\n[bold]No explosions performed.[/]")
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
            timeout_sec=0.75,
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
        if threshold != 10:
            output_lines.append(f"  Threshold: [cyan]{threshold}[/]")
        output_lines.append(f"  Max Success Boundary (floor(total/{threshold})): [yellow]{post_result.max_success_bound}[/]")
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
        current_text = result_display.renderable
        result_display.update(str(current_text) + "\n" + "\n".join(output_lines))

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
