# Vision: nexus_roller Evolution

This document captures the strategic vision for evolving nexus_roller beyond its current CLI base.

**Current State (Ground Zero):**
- Solid CLI tool with complete solver algorithms
- Comprehensive testing (23 unit tests, 3 smoke tests)
- Documentation (algorithms, usage, examples)
- v1.4 complete: simulation engine, probability calculations, histogram visualization

**Proposed Evolution Path:**
1. CLI → TUI (Terminal User Interface)
2. TUI → Local Web App (Single-player)
3. Local Web → Multi-player Web App

---

## Step 1: TUI (Terminal User Interface)

### Pros
- Natural extension of CLI (stays in terminal)
- Reuse 100% of solver logic
- Libraries available: `textual`, `rich`, `urwid`
- Good for live visualization (animated dice rolls, histogram updates)
- Interactive menus without learning web tech
- Portable (no browser dependency)
- Learn event-driven programming in familiar environment

### Cons
- Limited audience (terminal users only)
- Visual capabilities capped (no real graphics, constrained layouts)
- **Potentially throwaway work** if web is the real goal
- TUI testing harder than CLI testing
- Won't help you learn web stack
- May not justify time investment for intermediate step

### Best For
If you want better UX for power users while staying in terminal

---

## Step 2: Local Web App (Single-Player)

### Pros
- Unlock real UI/UX (CSS, animations, proper dice graphics)
- Accessible to non-technical users
- Reuse all solver logic as Python backend (Flask/FastAPI)
- **Good prototype** for multi-player without complexity
- Learn web fundamentals (frontend + backend architecture)
- Easier testing (browser devtools, visual snapshots)
- Can deploy locally or share via ngrok/localhost

### Cons
- **Why build single-player web when multi-player is the goal?**
- More complex than TUI but less valuable than multi-player
- Deployment overhead for single-user experience
- Could skip directly to multi-player with "solo mode"
- Need to learn HTML/CSS/JS + backend integration

### Best For
Learning web development without multi-player complexity first

---

## Step 3: Multi-player Web App

### Pros
- **Highest value**: Shared dice rolling for actual gameplay
- Enables collaboration (players see same rolls)
- Modern stack: WebSockets for real-time, database for persistence
- Community building potential
- Could add: rooms, user accounts, roll history, campaigns
- URL-shareable (easy onboarding)

### Cons
- **Most complex**: frontend + backend + database + real-time + auth
- Infrastructure costs (hosting, domain, SSL certificates)
- Security surface (CSRF, XSS, SQL injection, auth vulnerabilities)
- Scalability challenges (concurrent users, WebSocket connections)
- Ongoing maintenance burden
- Largest time investment

### Best For
If goal is building a product/community tool

---

## Alternative Paths

### Path A: CLI → Local Web → Multi-player Web
**Your proposed path**
- **Pros:** Gradual learning, each step builds on previous
- **Cons:** TUI skipped (maybe good), local web might be unnecessary intermediate

### Path B: CLI → Multi-player Web (skip local web)
- **Pros:** Most efficient if multi-player is the goal, build "solo mode" into multi-player from start
- **Cons:** Steep learning curve, everything at once

### Path C: CLI → TUI only
- **Pros:** Better UX for terminal users, minimal new tech
- **Cons:** Doesn't achieve web/multi-player vision

### Path D: Keep CLI, build Multi-player Web as separate project
- **Pros:** CLI remains reference implementation, web can experiment without breaking existing tool
- **Cons:** Maintaining two projects

---

## Recommendations by Goal

### If goal = Learning web development
- **Path:** CLI → Local Web → Multi-player Web ✓
- Skip TUI (won't teach web skills, might be throwaway work)

### If goal = Product for actual players
- **Path:** CLI → Multi-player Web directly
- Include "solo practice mode" in multi-player app
- Skip TUI and local-only web

### If goal = Better UX for personal/power users
- **Path:** CLI → TUI only
- Don't invest in web unless planning to maintain it

### If goal = Exploration/fun
- **Path:** Your proposed path is fine
- Try each step, see what sticks
- TUI could be fun learning experience even if throwaway

---

## Tech Stack Suggestions

### Local Web App
- **Backend:** Flask or FastAPI (Python)
- **Frontend:** Vanilla JS + HTML/CSS (keep it simple)
- **Database:** None needed (stateless)

### Multi-player Web App
- **Backend:** FastAPI + WebSockets (Socket.IO)
- **Frontend:** React or Vue (component-based)
- **Database:** PostgreSQL or SQLite
- **Real-time:** Socket.IO or native WebSockets
- **Hosting:** Railway, Render, or DigitalOcean

---

## Decision Point

**Key question to answer:** What's your actual goal?
- Learning (incremental web skills)
- Product (tool for real players)
- Exploration (try different approaches)

This determines whether to:
- Skip TUI entirely
- Skip local-only web
- Build incrementally vs jump to end goal

**Recommendation:** If multi-player is the true goal, skip TUI and local-only web. Build multi-player with solo mode from the start. But if you want to learn incrementally, the proposed path works - just accept TUI might be throwaway learning.

---

## Status

**Completed Steps:**
- ✅ CLI Base (v1.1-1.4): Solvers, simulation, probability engine
- ✅ TUI Foundation (v1.5): Basic interactive interface
- ✅ TUI Enhanced (v1.6): Session history, statistics, help system

**Decision Made:** Path D - Keep this project stable, build web as separate project
**This Project:** Feature-complete, maintenance mode (v1.6+)
**New Project:** nexus_roller_web (multiplayer web app)
**Last Updated:** 2026-02-20

---

## Evolution Complete for This Project

This project (nexus_roller) is now **complete and stable**:
- Excellent CLI for power users
- Feature-rich TUI for interactive terminal use
- Comprehensive documentation and tests
- Reference implementation for solver algorithms

**Future of this project:** Maintenance only (bug fixes, minor polish)
**Future of web vision:** New separate project (nexus_roller_web)

See NEW_PROJECT_SETUP.md for web project plan.
