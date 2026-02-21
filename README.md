# nexus_roller

A deterministic, success-maximizing d10 CLI engine with explosion mechanics, exact optimization, and Monte Carlo simulation support.

nexus_roller maximizes the number of success groups where the sum of dice in a group is >= threshold (default 10), using the minimum number of dice per success.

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

Python 3.10+ recommended.

**Dependencies:**
- CLI mode: No external dependencies (pure Python stdlib)
- TUI mode: Requires `textual` (`pip install textual`)

Clone and run:
    git clone <repo>
    cd nexus_roller

    # CLI mode
    python3 nexus_roller.py 8

    # TUI mode (install textual first)
    pip install textual
    python3 nexus_roller_tui.py

---

## Usage Modes

**1. Terminal UI (Interactive TUI)**

Launch the interactive terminal interface:
    python3 nexus_roller_tui.py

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

Roll 8 dice (script):
    python3 nexus_roller.py 8

Roll 8 dice (module):
    python3 -m nexus_roller 8

Roll with explosions always on:
    python3 nexus_roller.py 8 --explode y

Never explode (non-interactive):
    python3 nexus_roller.py 8 --explode n

Use deterministic seed:
    python3 nexus_roller.py 8 --seed 42

Inject specific dice values:
    python3 nexus_roller.py --dice "10,9,5,3,2,1"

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
    --mode fast
    --mode smart
    --mode exact   (default)
    --mode strict

Descriptions:
- fast   : heuristic only
- smart  : heuristic + repair pass
- exact  : exact solver with timeout fallback
- strict : exact only, no fallback

---

## Threshold Customization

Set custom success threshold (default: 10):
    python3 nexus_roller.py 8 --threshold 12
    python3 nexus_roller.py --dice "5,4,3,2,1" --threshold 5

---

## JSON Output

Structured JSON output for scripting:
    python3 nexus_roller.py 8 --format json
    python3 nexus_roller.py 10 --format json --explode y

Compact output mode:
    python3 nexus_roller.py 8 --quiet

---

## Simulation Mode (v1.4)

Run 10,000 trials:
    python3 nexus_roller.py 8 --simulate 10000

With explosions:
    python3 nexus_roller.py 8 --simulate 10000 --explode y

Probability of hitting >= 5 successes:
    python3 nexus_roller.py 8 --simulate 20000 --explode y --target 5

Histogram:
    python3 nexus_roller.py 8 --simulate 10000 --hist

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
    python3 test_nexus_roller.py

Run smoke tests:
    python3 test.py

Unit tests cover:
- Solver algorithms (heuristic, exact, repair)
- Helper functions (count conversion, candidate generation)
- Property invariants (valid successes, dice conservation)
- Edge cases (empty pool, threshold boundaries)
- Regression tests (known bugs)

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

See CHANGELOG.md
