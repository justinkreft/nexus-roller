# nexus_roller

A deterministic, success-maximizing d10 CLI engine with explosion mechanics, exact optimization, and Monte Carlo simulation support.

nexus_roller maximizes the number of success groups where the sum of dice in a group is >= threshold (default 10), using the minimum number of dice per success.

📚 **[Complete Documentation Index](docs/DOCUMENTATION_INDEX.md)** | 🚀 **[Quick Start Guide](docs/setup/QUICKSTART.md)**

---

## Features

- Exact solver (branch-and-bound)
- Heuristic fallback with timeout protection
- Local repair pass for near-optimal recovery
- Explosion chaining (natural 10s reroll recursively)
- Success meter + overfill metric
- Deterministic seeding
- JSON output
- Monte Carlo simulation engine
- ASCII histogram support
- Interactive TUI with session tracking
- Session history and statistics

---

## Installation

**Requirements:** Python 3.10 or higher

**Quick Install (Recommended)**

First, navigate to the nexus_roller directory:
```bash
cd nexus_roller
```

Then run the install script:
```bash
./INSTALL.sh
```

Or install manually with pip:
```bash
# Option 1: Quick install with TUI support
pip3 install -e ".[tui]"

# Option 2: Virtual environment (recommended for isolation)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[tui]"
```

**Troubleshooting**: If you get "No such file or directory", make sure you're in the `nexus_roller` directory first (`cd nexus_roller`)

**Need Help?** See the [Quick Start Guide](docs/setup/QUICKSTART.md) for detailed setup instructions, or [check your Python version](docs/setup/check_python.sh) if you're having issues.

**Verify Installation**
```bash
nexus-roller 10          # CLI: roll 10 dice
nexus-roller-tui         # TUI: interactive interface
nexus-roller --help      # See all options
```

**Dependencies:**
- CLI mode: No external dependencies (pure Python stdlib)
- TUI mode: `textual>=0.80.0` (auto-installed with `[tui]` option)

---

## Usage Modes

**1. Terminal UI (Interactive TUI)**

Launch the interactive terminal interface:
```bash
nexus-roller-tui
```

Features:
- Visual interface with forms and buttons
- Real-time dice rolling with color-coded results
- Session history tracking (last 100 rolls)
- Live statistics (avg successes, best/worst, explosion rate)
- Help screen with keyboard shortcuts (press H or ?)
- Toggleable stats panel (press S)
- Keyboard shortcuts (R=roll, C=clear, S=toggle stats, H=help, Q=quit)
- Configurable settings (mode, explosions, threshold)

See TUI_GUIDE.md for full documentation.

**2. Command Line (CLI)**

Roll 8 dice:
```bash
nexus-roller 8
```

Roll with explosions always on:
```bash
nexus-roller 8 --explode y
```

Never explode (non-interactive):
```bash
nexus-roller 8 --explode n
```

Use deterministic seed:
```bash
nexus-roller 8 --seed 42
```

Inject specific dice values:
```bash
nexus-roller --dice "10,9,5,3,2,1"
```

Alternative (run as module):
```bash
python3 -m nexus_roller 8
```

---

## Library Usage

Use nexus_roller as a library in your own projects:

```python
from nexus_roller import maximize_successes, roll_d10
import random

# Roll 10 dice
rng = random.Random(42)
dice = roll_d10(10, rng)

# Find optimal grouping
successes, remainders, used_exact, timed_out = maximize_successes(
    dice,
    timeout_sec=1.0,
    mode="exact",
    threshold=10
)

print(f"Successes: {len(successes)}")
print(f"Success groups: {successes}")
print(f"Remainders: {remainders}")
```

Import specific solvers:
```python
from nexus_roller import (
    maximize_successes_heuristic,
    maximize_successes_exact,
    maximize_successes_repair
)

# Fast heuristic solver
successes, remainders = maximize_successes_heuristic([10, 9, 8, 7, 6])

# Exact solver with timeout
successes, remainders = maximize_successes_exact(
    [10, 9, 8, 7, 6],
    timeout_sec=0.5,
    threshold=10
)
```

Run simulations programmatically:
```python
from nexus_roller import run_simulation

# Returns exit code (0 for success)
run_simulation(
    n=8,
    num_trials=1000,
    seed=42,
    timeout_sec=1.0,
    mode="fast",
    explode=True,
    threshold=10,
    output_format="json",
    quiet=False,
    target=5,
    show_hist=True
)
```

---

## Solver Modes

Available modes:
```bash
nexus-roller 8 --mode fast    # Heuristic only
nexus-roller 8 --mode smart   # Heuristic + repair pass
nexus-roller 8 --mode exact   # Exact solver with timeout fallback (default)
nexus-roller 8 --mode strict  # Exact only, no fallback
```

Descriptions:
- **fast**: Heuristic only, fastest option
- **smart**: Heuristic + repair pass
- **exact**: Exact solver with timeout fallback (default)
- **strict**: Exact only, no fallback (may run indefinitely)

---

## Threshold Customization

Set custom success threshold (default: 10):
```bash
nexus-roller 8 --threshold 12
nexus-roller --dice "5,4,3,2,1" --threshold 5
```

---

## JSON Output

Structured JSON output for scripting:
```bash
nexus-roller 8 --format json
nexus-roller 10 --format json --explode y
```

Compact output mode:
```bash
nexus-roller 8 --quiet
```

---

## Simulation Mode (v1.4)

Run 10,000 trials:
```bash
nexus-roller 8 --simulate 10000
```

With explosions:
```bash
nexus-roller 8 --simulate 10000 --explode y
```

Probability of hitting >= 5 successes:
```bash
nexus-roller 8 --simulate 20000 --explode y --target 5
```

Histogram:
```bash
nexus-roller 8 --simulate 10000 --hist
```

---

## Philosophy

- Deterministic when needed
- Exact when possible
- Bounded when necessary
- Designed for live table use
- Scales to probability modeling

---

## Algorithm Overview

### The Problem
Given N d10 dice, group them to maximize the number of success groups where each group's sum >= threshold (default 10).

### Three Solver Strategies

**Fast Mode (Heuristic)**
- Three-phase greedy algorithm:
  1. Extract dice >= threshold as single-die successes
  2. Pair smallest + largest dice
  3. Group remaining dice starting from largest
- O(n log n) complexity
- Not optimal but very fast
- Good for large pools and simulation

**Smart Mode (Heuristic + Repair)**
- Runs fast heuristic
- Then applies local optimization:
  1. Extract smallest die from each multi-die success (if valid)
  2. Try to build new successes from enlarged remainder pool
  3. Keep improvement if success count increases
- Can escape some heuristic local maxima
- Still O(n log n), just 2x the heuristic runtime

**Exact Mode (Branch-and-Bound)**
- Provably optimal via exhaustive search with pruning
- Uses multiset representation to reduce state space
- Key insight: No optimal solution uses >= 2*threshold pips in one success
  - Better to split into two successes
  - Limits candidate groups to threshold <= sum <= 2*threshold-1
- Memoizes all states for instant lookup
- Timeout protection (0.75s default) falls back to heuristic
- Practical for pools up to ~250 dice

**Strict Mode**
- Exact solver without timeout fallback
- May run indefinitely on complex pools
- Use only when optimality is critical

### Why Multiple Modes?
- **Speed vs optimality tradeoff**: Exact is slower but guaranteed optimal
- **Simulation needs speed**: 10,000 trials with exact solver would be impractical
- **Auto-default to fast**: Simulation mode uses fast unless --mode explicitly set
- **Progressive enhancement**: Start fast, use smart if close to ceiling, use exact when certainty matters

---

## Testing

Run unit tests:
```bash
pytest test_nexus_roller.py
# or
python3 test_nexus_roller.py
```

Run TUI tests:
```bash
pytest test_tui.py
# or
python3 test_tui.py
```

Unit tests cover:
- Solver algorithms (heuristic, exact, repair)
- Helper functions (count conversion, candidate generation)
- Property invariants (valid successes, dice conservation)
- Edge cases (empty pool, threshold boundaries)
- Regression tests (known bugs)
- TUI components and interactions

---

## Package Structure

nexus_roller is organized as a modular package:

```
nexus_roller/
├── core.py         # Constants and data structures (Result, Telemetry)
├── dice.py         # Dice rolling and explosion mechanics
├── helpers.py      # Exact solver utility functions
├── solvers.py      # All solver algorithms (heuristic, exact, repair)
├── formatters.py   # Output formatting (pretty, JSON, histograms)
├── simulation.py   # Monte Carlo simulation engine
├── cli.py          # CLI argument parsing and entry point
├── __init__.py     # Public API exports
└── __main__.py     # Module entry point
```

Import from top-level for public API:
```python
from nexus_roller import maximize_successes, Result, THRESHOLD
```

Import from submodules for advanced usage:
```python
from nexus_roller.helpers import _generate_candidate_groups
from nexus_roller.formatters import render_histogram
from nexus_roller.simulation import compute_result
```

---

## Version History

See [changelog.md](changelog.md)

---

## Documentation

**Complete documentation available in [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md)**

- Setup guides for new computers
- Python upgrade instructions
- Developer documentation
- Architecture decisions
- Release notes
