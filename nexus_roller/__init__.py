"""
nexus_roller - Deterministic success-maximizing d10 CLI engine.

Public API for importing into other projects.
"""

# Core data structures
from .core import Result, Telemetry, THRESHOLD, DIE_SIDES, MAX_EXACT_DICE, DEFAULT_EXACT_TIMEOUT_SEC

# Dice rolling
from .dice import roll_d10, resolve_explosions

# Solvers
from .solvers import (
    maximize_successes_heuristic,
    maximize_successes_exact,
    maximize_successes_repair,
    maximize_successes,
)

# Simulation
from .simulation import compute_result, run_single_trial, run_simulation

# Formatters
from .formatters import format_report, format_json, render_histogram, C

# CLI
from .cli import main, run_once, parse_args

# TUI
from .tui import run_tui


__all__ = [
    # Constants
    "THRESHOLD",
    "DIE_SIDES",
    "MAX_EXACT_DICE",
    "DEFAULT_EXACT_TIMEOUT_SEC",
    # Data structures
    "Result",
    "Telemetry",
    # Dice
    "roll_d10",
    "resolve_explosions",
    # Solvers
    "maximize_successes_heuristic",
    "maximize_successes_exact",
    "maximize_successes_repair",
    "maximize_successes",
    # Simulation
    "compute_result",
    "run_single_trial",
    "run_simulation",
    # Formatters
    "format_report",
    "format_json",
    "render_histogram",
    "C",
    # CLI
    "main",
    "run_once",
    "parse_args",
    # TUI
    "run_tui",
]
