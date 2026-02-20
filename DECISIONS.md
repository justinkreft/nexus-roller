# Decisions Log

This file captures consequential implementation decisions made during development.

## Purpose

- Record what we decided and why
- Provide context for future changes
- Make implicit reasoning explicit
- Prevent relitigating settled questions

## Format

**Date:** YYYY-MM-DD
**Decision:**
**Context:**
**Alternatives considered:**
**Reasoning:**
**Who decided:** Lead / Joint / Assistant's recommendation accepted

---

## Log

### 2026-02-20: TUI Framework Selection

**Decision:** Use Textual (not curses, urwid, or blessed)

**Context:**
- Building first TUI for nexus_roller
- Need modern, maintainable framework
- Want Rich integration for colored output

**Alternatives considered:**
1. **curses** - Standard library, mature
2. **urwid** - Mature, good widget library
3. **blessed** - Simpler than curses
4. **Textual** - Modern, Rich integration, CSS-like styling

**Reasoning:**
- Textual has modern API (async, compose pattern)
- Built on Rich (we already use ANSI colors)
- CSS-like styling familiar to web devs
- Active development (v8.0.0)
- Good for rapid prototyping

**Who decided:** Joint (user approved after seeing it work)

---

### 2026-02-20: TUI vs CLI Feature Parity

**Decision:** TUI is simpler than CLI, not feature-equivalent

**Context:**
- User found "threshold" confusing in TUI
- TUI has different use case than CLI
- Not all features need to be everywhere

**Alternatives considered:**
1. **Full parity** - Every CLI option in TUI
2. **TUI-only features** - Make TUI more powerful
3. **Different features** - TUI for casual, CLI for power users

**Reasoning:**
- TUI users want quick, interactive rolls with sensible defaults
- CLI users want scriptability and customization
- Threshold is advanced - 99% of users want threshold=10
- Simplicity matters more than completeness in TUI
- Can always add features later if needed

**Decision:**
- TUI: Fixed threshold (10), simple controls
- CLI: Full customization, all options
- Each interface optimized for its use case

**Who decided:** User request (said "remove threshold, it is confusing")

---

### 2026-02-20: Explosion Button Placement

**Decision:** Put explosion decision buttons in result display, not control panel

**Context:**
- User couldn't find buttons in control panel
- Tried: control panel bottom, scrolling, instructions
- Still confusing

**Alternatives considered:**
1. **Control panel with scroll** - Buttons at bottom, user scrolls
2. **Modal dialog** - Pop-up overlay for decision
3. **Result display inline** - Buttons appear with results
4. **Auto-explode** - Remove choice, always explode or never

**Reasoning:**
- User's eyes are on results when decision needed
- "Natural 10s detected" message is in results
- Buttons next to message = obvious connection
- No hunting or scrolling needed
- Modal would interrupt flow
- Auto-explode removes player agency

**Who decided:** Joint (tried control panel first, user feedback drove change)

---

### 2026-02-20: Module Structure for Refactoring

**Decision:** Split into 9 focused modules (core, dice, helpers, solvers, formatters, simulation, cli, tui)

**Context:**
- Had 1300-line monolithic script
- About to build TUI, needed clean imports
- Wanted reusable components

**Alternatives considered:**
1. **Keep monolith** - One file, simple imports
2. **3 modules** - Core, CLI, TUI (minimal split)
3. **9 modules** - Full separation of concerns
4. **More modules** - Split solvers into separate files

**Reasoning:**
- TUI needs to import dice rolling, solvers, formatters
- Don't want TUI to import CLI code
- Each module should fit in ~200-400 lines (human-scale)
- Separation makes testing easier
- 9 modules hits sweet spot (not too few, not too many)

**Structure chosen:**
```
nexus_roller/
├── core.py         # Data structures, constants
├── dice.py         # Roll mechanics
├── helpers.py      # Exact solver utilities
├── solvers.py      # All solver algorithms
├── formatters.py   # Output formatting
├── simulation.py   # Monte Carlo engine
├── cli.py          # CLI interface
├── tui.py          # TUI interface
└── __init__.py     # Public API
```

**Who decided:** Joint (I proposed, user said "refactor now")

---
