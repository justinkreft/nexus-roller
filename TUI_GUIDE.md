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
┌────────────────────────────────────────────────────────────────────────────┐
│ Nexus Roller                                                        v1.6   │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌──────────┐  ┌────────────────────┐  ┌───────────────────────────────┐  │
│  │ Controls │  │ Results            │  │ Session Stats & History       │  │
│  │          │  │                    │  │                               │  │
│  │ Dice:    │  │ Ready to roll!     │  │ Session Stats                 │  │
│  │ [10]     │  │                    │  │ ─────────────────             │  │
│  │          │  │ Enter dice count   │  │ Rolls: 15                     │  │
│  │ Mode:    │  │ and press Roll.    │  │ Avg Success: 4.2              │  │
│  │ [Exact▼] │  │                    │  │ Best: 8  Worst: 2             │  │
│  │          │  │                    │  │ Explosions: 60% (9/15)        │  │
│  │ Explode: │  │                    │  │ ───────────────────           │  │
│  │ [Ask ▼]  │  │                    │  │ History                       │  │
│  │          │  │                    │  │ 14:30 5d → 2s (E)             │  │
│  │ [Roll]   │  │                    │  │ 14:29 10d → 5s (E)            │  │
│  │ [Clear]  │  │                    │  │ 14:28 8d → 3s+1 (E) 💥        │  │
│  └──────────┘  └────────────────────┘  └───────────────────────────────┘  │
│                                                                              │
├────────────────────────────────────────────────────────────────────────────┤
│ R Roll  C Clear  S Toggle Stats  H Help  Q Quit                           │
└────────────────────────────────────────────────────────────────────────────┘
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
- `S`: Toggle stats/history panel visibility
- `H` or `?`: Show help screen with all keyboard shortcuts
- `Q`: Quit application

**Tip**: Press `H` anytime to see the help screen with all available shortcuts!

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

## Session Features (v1.6)

### Session History

The right panel displays a scrollable history of all rolls made during the current session:

```
History
───────
14:30 5d → 2s (E)
14:29 10d → 5s (E)
14:28 8d → 3s+1 (E) 💥
14:27 12d → 6s (E)
14:26 15d → 7s (E)
...
```

**Format**: `[HH:MM:SS] XdY → Zs (mode) [explosion_indicator]`
- Timestamp shows when the roll was made
- Dice count (e.g., "10d" = 10 dice)
- Success count (e.g., "5s" = 5 successes)
- Success delta for explosions (e.g., "3s+2" = gained 2 additional successes)
- Mode indicator: (F)ast, (S)mart, (E)xact, or (St)rict
- 💥 appears when explosion occurred

**Note**: History keeps last 100 rolls in memory (older entries auto-trimmed)

### Session Statistics

The top of the right panel shows aggregate statistics for your session:

```
Session Stats
─────────────
Rolls: 15
Avg Success: 4.2
Best: 8  Worst: 2
Explosions: 60% (9/15)
```

**Metrics tracked**:
- **Rolls**: Total number of rolls made this session
- **Avg Success**: Average number of successes per roll (decimal)
- **Best**: Highest success count from any single roll
- **Worst**: Lowest success count from any single roll
- **Explosions**: Percentage and count of rolls that exploded

Statistics update in real-time after each roll.

### Panel Toggle

Press `S` to collapse/expand the stats/history panel:
- **Expanded** (default): Full 50-character wide panel with stats and history
- **Collapsed**: Narrow indicator to maximize screen space for results

Data is preserved when toggled - expanding the panel shows all accumulated history and stats.

### Help Screen

Press `H` or `?` to show a centered help screen with all keyboard shortcuts:

```
╔═══════════════════════════════════╗
║     NEXUS ROLLER - SHORTCUTS      ║
╠═══════════════════════════════════╣
║                                   ║
║  r       Roll dice                ║
║  c       Clear results            ║
║  s       Toggle stats panel       ║
║  h / ?   Show this help           ║
║  ESC     Close help               ║
║  q       Quit application         ║
║                                   ║
╚═══════════════════════════════════╝
```

Press `ESC` or `Q` to close the help screen and return to the main interface.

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
4. **Session Context**: Check stats panel to see your rolling patterns and averages
5. **History Review**: Scroll through history to compare current roll to past results
6. **Help Access**: Press `H` anytime to see all keyboard shortcuts
7. **Screen Space**: Press `S` to toggle stats panel if you need more room for results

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

### Multiple Rolls with History Tracking
1. Configure settings once
2. Press `R` to roll
3. View results in center panel
4. Check history panel to see roll added to history
5. Press `R` again for new roll (previous rolls remain in history)
6. Compare results across multiple rolls using history and stats
7. Press `C` to clear current result display (history is preserved)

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

## Planned Features (Future)

- Session persistence (save/load history to file)
- History export to CSV/JSON
- History search and filtering
- Deterministic seed input field
- Simulation mode integration
- Distribution histogram in stats panel
- Theme customization
- Compare mode (side-by-side roll comparison)
- Bookmarking favorite rolls

## Technical Details

**Framework**: Textual 8.0.0+
**Performance**: Same solvers as CLI mode
**State**: Session-scoped (history + stats in memory, no disk persistence)
**History Capacity**: Last 100 rolls (auto-trimmed)
**Thread Safety**: Single-threaded
**Memory**: ~5-10MB baseline + ~50KB per 100 history entries
**Layout**: Three-column responsive design (Controls 30ch | Results 1fr | Stats 50ch)

## Feedback

Report TUI bugs or feature requests in GitHub issues with `[TUI]` prefix.
