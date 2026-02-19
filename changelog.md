# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog.
Versioning follows a pragmatic semantic approach for CLI evolution.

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