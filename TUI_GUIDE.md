# Nexus Roller TUI Guide

Interactive Terminal User Interface for nexus_roller.

## Quick Start

```bash
# Install textual if not already installed
pip install textual

# Launch TUI
python3 nexus_roller_tui.py
```

## Interface Overview

```
┌─────────────────────────────────────────────────────────────┐
│ Nexus Roller                                         v1.5   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐  ┌────────────────────────────────┐  │
│  │ Control Panel    │  │ Results                        │  │
│  │                  │  │                                │  │
│  │ Dice Count:      │  │ Ready to roll!                 │  │
│  │ [10________]     │  │                                │  │
│  │                  │  │ Enter dice count and           │  │
│  │ Solver Mode:     │  │ press Roll.                    │  │
│  │ [Exact ▼]        │  │                                │  │
│  │                  │  │                                │  │
│  │ Explosions:      │  │                                │  │
│  │ [Ask ▼]          │  │                                │  │
│  │                  │  │                                │  │
│  │ Threshold:       │  │                                │  │
│  │ [10________]     │  │                                │  │
│  │                  │  │                                │  │
│  │ [Roll] [Clear]   │  │                                │  │
│  └──────────────────┘  └────────────────────────────────┘  │
│                                                               │
├─────────────────────────────────────────────────────────────┤
│ R Roll  C Clear  Q Quit                                     │
└─────────────────────────────────────────────────────────────┘
```

## Controls

### Input Fields

**Dice Count**
- Enter number of d10 dice to roll
- Valid range: 1-10,000
- Example: `10`

**Solver Mode**
- `Fast (Heuristic)`: Greedy algorithm, very fast
- `Smart (Heuristic + Repair)`: Heuristic with local optimization
- `Exact (Optimal with timeout)`: Branch-and-bound with 0.75s timeout
- `Strict (Exact only)`: No timeout fallback (may hang on large pools)

**Explosions**
- `Ask each time`: Prompt before exploding (TUI doesn't prompt yet, defaults to no)
- `Always explode`: Automatically explode all natural 10s
- `Never explode`: Skip explosion mechanics

**Threshold**
- Success threshold (sum required for success group)
- Default: 10
- Valid range: 1-100

### Buttons

- **Roll Dice**: Execute roll with current settings
- **Clear**: Clear result display

### Keyboard Shortcuts

- `R`: Roll dice (same as clicking Roll button)
- `C`: Clear results (same as clicking Clear button)
- `Q`: Quit application

## Output Format

### Pre-Explosion Results

```
============================================================
NEXUS ROLLER — PRE-EXPLOSION
============================================================

Dice Pool (10 dice):
  [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]

Successes: 4/5
  #01: [10] (sum=10)
  #02: [9, 1] (sum=10)
  #03: [8, 2] (sum=10)
  #04: [7, 3] (sum=10)

Remainders (2 dice):
  [6, 5, 4]

Statistics:
  Total Sum: 55
  Threshold: 10
  Overfill: 0 pips
  Mode: exact
  Status: OPTIMAL
```

### Post-Explosion Results

When explosions are enabled and natural 10s are rolled:

```
💥 EXPLOSIONS!
  Natural 10s: 2

============================================================
NEXUS ROLLER — POST-EXPLOSION
============================================================

Explosion Rolls:
  [8, 3]

Final Pool (12 dice):
  [10, 10, 9, 8, 8, 7, 6, 5, 4, 3, 2, 1]

  Color coding:
  - Yellow: Natural 10s
  - Cyan: Normal dice
  - Magenta: Exploded dice

Successes: 5/6
  #01: [10] (sum=10)
  #02: [10] (sum=10)
  ...
```

## Color Coding

- **Yellow (bold)**: Natural 10s (from initial roll)
- **Cyan**: Normal dice values
- **Magenta (bold)**: Exploded dice (from explosion rolls)
- **Green**: Success information
- **Red**: Remainder information
- **Blue**: Dice pool headers

## Tips

1. **Performance**: Use `fast` mode for large pools (100+ dice)
2. **Accuracy**: Use `exact` mode for small-medium pools (<50 dice)
3. **Explosions**: Set to "Always" or "Never" for faster workflow
4. **Seed**: Currently uses random seed (determinism coming in v1.6)

## Common Workflows

### Quick Roll
1. Enter dice count: `10`
2. Press `R` or click Roll
3. View results

### Configured Roll
1. Enter dice count: `20`
2. Select mode: `Smart`
3. Select explosions: `Always explode`
4. Change threshold: `12`
5. Press `R` or click Roll

### Multiple Rolls
1. Configure settings once
2. Press `R` to roll
3. Press `C` to clear
4. Press `R` again for new roll with same settings

## Troubleshooting

**Error: Dice count must be > 0**
- Enter a positive integer

**Error: Threshold must be between 1 and 100**
- Adjust threshold to valid range

**TUI won't launch**
- Ensure textual is installed: `pip install textual`
- Check Python version: 3.10+ required

**Slow performance**
- Use `fast` or `smart` mode for large dice pools
- Exact mode times out on complex pools (25+, 100+)

## Planned Features (v1.6+)

- Session history (view past rolls)
- Statistics tracking (average successes, explosion rate)
- Deterministic seed input field
- Help screen with keyboard shortcuts
- Simulation mode integration
- Theme customization
- Export results to file
- Compare mode (side-by-side roll comparison)

## Technical Details

**Framework**: Textual 8.0.0+
**Performance**: Same solvers as CLI mode
**State**: Ephemeral (no persistence yet)
**Thread Safety**: Single-threaded
**Memory**: Minimal (~5MB baseline + roll data)

## Feedback

Report TUI bugs or feature requests in GitHub issues with `[TUI]` prefix.
