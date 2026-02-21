# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog.
Versioning follows a pragmatic semantic approach for CLI evolution.

---

## [1.6] - 2026-02-20 - TUI Session Features

### Added
- **Session History Tracking**: View all rolls from current session
  - Displays last 20 rolls in reverse chronological order
  - Compact format with timestamp, dice count, successes, mode, and explosion indicator
  - Maintains up to 100 entries in memory (auto-trims older entries)
  - Scrollable history panel
- **Session Statistics**: Real-time aggregate metrics
  - Total rolls count
  - Average successes per roll
  - Best and worst roll tracking
  - Explosion rate (percentage and count)
  - Mode usage breakdown
- **Help Screen**: In-app keyboard shortcut reference
  - Press `H` or `?` to show help overlay
  - Lists all available keyboard shortcuts
  - Dismissible with `ESC` or `Q`
- **Stats Panel Toggle**: Collapsible stats/history panel
  - Press `S` to toggle panel visibility
  - Preserves data when collapsed
  - Maximizes screen space for results when hidden
- **New Keyboard Shortcuts**:
  - `S` - Toggle stats/history panel
  - `H` - Show help screen
  - `?` - Show help screen (alternate)

### Changed
- TUI layout expanded from 2-column to 3-column design
  - Left: Controls (30 chars)
  - Center: Results (flexible width)
  - Right: Stats/History (50 chars, toggleable)
- Control panel width reduced from 40 to 30 characters for better balance
- Buttons changed from horizontal to vertical layout (stacked) for better visibility
- Updated footer to show new keyboard shortcuts

### Technical
- Added `RollHistoryEntry` dataclass for structured history records
- Added `SessionStats` dataclass for aggregate statistics
- Added `HistoryPanel` widget with stats and scrollable history sections
- Added `HelpScreen` modal screen class
- Added `BindingsFooter` custom widget to explicitly display keyboard shortcuts
- Implemented `_record_roll()`, `_update_stats_display()`, and `_update_history_display()` helper methods
- All roll completion points now record to history and update stats
- Fixed container heights (100% → 1fr) for proper layout with header/footer
- File size: 531 → 855 lines (+324 lines)
- Test coverage: 19 → 42 tests (+23 tests, all passing)

### Documentation
- Updated TUI_GUIDE.md with comprehensive session features documentation
- Updated README.md to highlight new TUI capabilities
- Created TUI_ENHANCEMENTS_SUMMARY.md with implementation details
- Created TUI_BEFORE_AFTER.md with visual comparisons
- Created MANUAL_TEST_TUI_ENHANCEMENTS.md with testing procedures

### Notes
- Session data is ephemeral (no disk persistence)
- History limited to last 100 entries to prevent unbounded memory growth
- Stats calculations are O(1) aggregates, not recalculated from history
- No regressions in existing TUI or CLI functionality

---

## [1.5] - 2026-02-20 - TUI Foundation

### Added
- Interactive Terminal User Interface (TUI) using Textual framework
- Visual controls for dice count, solver mode, and explosion settings
- Real-time result display with color-coded dice pools
- Explosion decision buttons for "Ask" mode
- Keyboard shortcuts: R (roll), C (clear), Q (quit)
- Two-panel layout: Controls + Results
- ANSI color support in TUI results

### Technical
- New file: `nexus_roller/tui.py` (531 lines)
- New file: `nexus_roller_tui.py` (entry point)
- New file: `test_tui.py` (comprehensive TUI tests)
- Requires `textual` package for TUI mode
- CLI mode remains dependency-free

---

## [1.4] - 2026-02-19 - Probability Engine

### Added
- `--simulate N` Monte Carlo simulation mode
- `--target K` probability calculation (P(successes ≥ K))
- `--hist` ASCII histogram output
- Simulation telemetry:
  - Exact solver usage count
  - Timeout count
  - Repair usage count
- Automatic fast-mode default for simulation (unless explicitly overridden)
- Full JSON output support for simulation results

### Notes
- Simulation requires non-interactive explosion choice
- `--dice` injection disabled during simulation

---

## [1.3] - 2026-02-18 - Automation & Threshold Generalization

### Added
- `--threshold INT` (configurable success threshold)
- `--format {pretty,json}`
- `--quiet` compact output mode
- Structured JSON output (pre + post blocks)

### Changed
- Exact and repair solvers now threshold-aware
- JSON mode disables prompts and ANSI color by default

### Compatibility
- Default threshold remains 10
- Default solver mode remains `exact`
- No regressions from v1.2

---

## [1.2] - 2026-02-18 - Solver Modes & Repair

### Added
- `--mode {fast, smart, exact, strict}`
- Local repair pass to improve near-ceiling results
- `--dice` injection mode
- `--explode {ask,y,n}` non-interactive explosion control
- Overfill metric (wasted pips inside successes)

### Notes
- Default behavior unchanged from v1.1
- Threshold fixed at 10

---

## [1.1] - Core Engine

### Added
- Exact branch-and-bound solver
- Solver timeout with heuristic fallback
- CLI dice count argument
- `--timeout`
- `--seed`
- ANSI-colored pretty output
- Explosion chaining support
- Explosion indicator + exploded dice highlighting
- Success meter
- Theoretical max boundary display
- Remainder dice count

### Design Philosophy
- Small pools → verified optimal
- Large pools → bounded runtime
- Terminal-first UX