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
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "roll", "Roll"),
        Binding("c", "clear", "Clear"),
    ]

    def __init__(self):
        super().__init__()
        self.rng = random.Random()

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

    def clear_results(self) -> None:
        """Clear the result display."""
        result_display = self.query_one("#result_display", ResultDisplay)
        result_display.update("Ready to roll!\n\nEnter dice count and press Roll.")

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
                result_display.update("[red]Error: Dice count must be > 0[/red]")
                return
            if n > 10000:
                result_display.update("[red]Error: Dice count must be <= 10000[/red]")
                return
        except ValueError:
            result_display.update("[red]Error: Please enter a valid number for dice count[/red]")
            return

        # Validate threshold
        try:
            threshold = int(threshold_input.value)
            if threshold < 1 or threshold > 100:
                result_display.update("[red]Error: Threshold must be between 1 and 100[/red]")
                return
        except ValueError:
            result_display.update("[red]Error: Please enter a valid threshold[/red]")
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
        output_lines.append(f"[bold cyan]{'=' * 60}[/bold cyan]")
        output_lines.append(f"[bold cyan]NEXUS ROLLER — PRE-EXPLOSION[/bold cyan]")
        output_lines.append(f"[bold cyan]{'=' * 60}[/bold cyan]")
        output_lines.append("")

        # Dice pool
        output_lines.append(f"[bold blue]Dice Pool ({len(initial_sorted)} dice):[/bold blue]")
        output_lines.append(f"  {self.format_dice_pool(initial_sorted)}")
        output_lines.append("")

        # Successes
        output_lines.append(f"[bold green]Successes: {len(pre_result.successes)}/{pre_result.max_success_bound}[/bold green]")
        for idx, group in enumerate(pre_result.successes, 1):
            output_lines.append(f"  #{idx:02d}: {group} (sum={sum(group)})")
        output_lines.append("")

        # Remainders
        output_lines.append(f"[bold red]Remainders ({len(pre_result.remainders)} dice):[/bold red]")
        output_lines.append(f"  {pre_result.remainders}")
        output_lines.append("")

        # Stats
        output_lines.append(f"[bold]Statistics:[/bold]")
        output_lines.append(f"  Total Sum: {pre_result.total_sum}")
        output_lines.append(f"  Threshold: {threshold}")
        output_lines.append(f"  Overfill: {pre_result.overfill} pips")
        output_lines.append(f"  Mode: {mode}")
        if pre_result.verified_optimal:
            output_lines.append(f"  Status: [green]OPTIMAL[/green]")
        else:
            output_lines.append(f"  Status: [yellow]Heuristic (not verified)[/yellow]")

        # Handle explosions
        tens = initial_sorted.count(10)
        if tens > 0 and explode_mode != "n":
            should_explode = explode_mode == "y"

            if should_explode:
                output_lines.append("")
                output_lines.append(f"[bold magenta]💥 EXPLOSIONS![/bold magenta]")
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
                output_lines.append(f"[bold cyan]{'=' * 60}[/bold cyan]")
                output_lines.append(f"[bold cyan]NEXUS ROLLER — POST-EXPLOSION[/bold cyan]")
                output_lines.append(f"[bold cyan]{'=' * 60}[/bold cyan]")
                output_lines.append("")

                output_lines.append(f"[bold magenta]Explosion Rolls:[/bold magenta]")
                output_lines.append(f"  {sorted(explosion_rolls, reverse=True)}")
                output_lines.append("")

                output_lines.append(f"[bold blue]Final Pool ({len(final_sorted)} dice):[/bold blue]")
                output_lines.append(f"  {self.format_dice_pool(final_sorted, explosion_rolls)}")
                output_lines.append("")

                output_lines.append(f"[bold green]Successes: {len(post_result.successes)}/{post_result.max_success_bound}[/bold green]")
                for idx, group in enumerate(post_result.successes, 1):
                    output_lines.append(f"  #{idx:02d}: {group} (sum={sum(group)})")
                output_lines.append("")

                output_lines.append(f"[bold red]Remainders ({len(post_result.remainders)} dice):[/bold red]")
                output_lines.append(f"  {post_result.remainders}")
                output_lines.append("")

                output_lines.append(f"[bold]Statistics:[/bold]")
                output_lines.append(f"  Total Sum: {post_result.total_sum}")
                output_lines.append(f"  Overfill: {post_result.overfill} pips")
                if post_result.verified_optimal:
                    output_lines.append(f"  Status: [green]OPTIMAL[/green]")
                else:
                    output_lines.append(f"  Status: [yellow]Heuristic (not verified)[/yellow]")

        result_display.update("\n".join(output_lines))

    def format_dice_pool(self, pool, explosions=None):
        """Format dice pool with color coding."""
        if explosions is None:
            explosions = []

        explosion_counts = {}
        for val in explosions:
            explosion_counts[val] = explosion_counts.get(val, 0) + 1

        parts = []
        for val in pool:
            is_exploded = explosion_counts.get(val, 0) > 0
            if is_exploded:
                explosion_counts[val] -= 1
                parts.append(f"[bold magenta]{val}[/bold magenta]")
            elif val == 10:
                parts.append(f"[bold yellow]{val}[/bold yellow]")
            else:
                parts.append(f"[cyan]{val}[/cyan]")

        return "[" + ", ".join(parts) + "]"


def run_tui():
    """Launch the TUI application."""
    app = NexusRollerApp()
    app.run()


if __name__ == "__main__":
    run_tui()
