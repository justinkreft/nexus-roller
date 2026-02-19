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

---

## Installation

Python 3.10+ recommended.

Run:
    python3 nexus_roller.py 8

---

## Basic Usage

Roll 8 dice:
    python3 nexus_roller.py 8

Roll with explosions always on:
    python3 nexus_roller.py 8 --explode y

Never explode (non-interactive):
    python3 nexus_roller.py 8 --explode n

Use deterministic seed:
    python3 nexus_roller.py 8 --seed 42

Inject specific dice values:
    python3 nexus_roller.py --dice "10,9,5,3,2,1"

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

## Version History

See CHANGELOG.md
