---

# 🚀 nexus_roller Vision Document

```markdown
# nexus_roller Vision

## Project Identity

nexus_roller is not just a dice roller.

It is a success-optimization engine for tabletop probability systems.

The core principle:
Maximize the number of threshold-based successes while minimizing dice consumption per success.

---

## Design Pillars

1. Deterministic Core
   - Exact solver available
   - Strict mode for validation
   - Seed support

2. Bounded Performance
   - Timeout protection
   - Heuristic fallback
   - Repair pass for near-optimal recovery

3. Analytical Capability
   - Theoretical boundary calculation
   - Overfill metric
   - Monte Carlo simulation
   - Distribution + percentile analysis

4. Automation Ready
   - JSON output
   - Non-interactive CLI
   - Scriptable interface

5. Table-First UX
   - Clear success meter
   - Explosion highlighting
   - Compact output modes

---

## Long-Term Direction (2.x+)

### 2.0 Goals
- Modular architecture (engine vs CLI separation)
- Packaging for pip distribution
- Dedicated simulation engine module
- Configurable dice sides (d6, d12, etc.)
- Multi-threshold systems
- Performance tuning for large Monte Carlo runs

### 2.x Ideas
- Expected value optimizer
- Strategy comparison mode
- CLI benchmarking mode
- Statistical export to CSV
- Web interface wrapper
- C-extension acceleration for solver core

---

## Intended Audience

- Tabletop RPG designers
- Dice mechanic designers
- Probability hobbyists
- Optimization enthusiasts
- Live play facilitators

---

## What nexus_roller Is Not

- A random number toy
- A graphics-heavy application
- A black-box probability calculator

It is transparent, deterministic, and mathematically explicit.

---

## Core Philosophy

Small pools → exact truth.
Large pools → bounded approximation.
Simulations → statistical clarity.

Precision first.
Speed second.
Clarity always.