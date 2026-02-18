# Development Guide

Project-specific technical rules for nexus_roller development.

## Core Principles

**Read before modify**
- Always read the full file before making changes
- Understand existing patterns and architecture
- No blind edits based on assumptions

**Test before commit**
- Run the tool with new features active
- Verify output matches expectations

**One feature per commit**
- Atomic changes only
- Each commit should be independently revertible
- No bundling unrelated changes

**No placeholders**
- Every commit is complete and functional
- No TODOs, no "implement later" stubs
- If you can't finish it, don't start it

## nexus_roller-Specific Rules

**Optimality claims must be proven**
- If code claims "optimal" or "verified optimal", it must be true
- Document the algorithm or proof
- Don't guess - verify mathematically or empirically

**Performance requirements**
- Exact solver must respect timeout (default 0.75s)
- Heuristic fallback must complete in reasonable time (<5s for any input)
- No unbounded loops without timeout protection

**Output consistency**
- JSON mode must be valid, parseable JSON
- Pretty mode must be human-readable
- No breaking changes to output format without version bump

**Threshold-awareness**
- All solvers (exact, heuristic, repair) must respect configurable threshold
- Don't hardcode threshold=10 assumptions

## Testing Protocol

**Current scale (single file, <1000 LOC):**
- Test the feature you're adding
- Try it with and without explosions
- Check one edge case
- Trust your judgment

**When the project grows (multiple files, external dependencies, packaging):**
- Formal test checklist activates
- Add automated tests
- Consider CI/CD

## What "Done" Means

A feature is done when:
- Code is written and tested
- Changelog is updated
- README is updated if user-facing
- No known bugs or edge case failures
- Performance requirements met

## Version Progression

Follow the changelog plan:
- v1.2: Solver modes + repair pass
- v1.3: Threshold generalization + automation
- v1.4: Simulation engine

Don't skip ahead. Build sequentially.

---

## See Also

**Governance documents:**
- **SOCIAL_CONTRACT.md** - How we work together (communication, collaboration, conflict resolution)
- **DECISIONS.md** - Log of consequential implementation choices
- **LESSONS.md** - Lessons learned from errors, reversions, and disagreements

This file (DEVELOPMENT.md) covers technical rules specific to nexus_roller.
The governance documents above apply to all collaborative work.
