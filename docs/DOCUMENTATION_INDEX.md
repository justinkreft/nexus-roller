# Nexus Roller Documentation

Complete documentation for the Nexus Roller project.

## Getting Started

**New User?** Start here:
1. [Quick Start Guide](setup/QUICKSTART.md) - Set up on a new computer
2. [README](../README.md) - Feature overview and usage examples
3. [TUI Guide](../TUI_GUIDE.md) - Interactive terminal interface guide

## Installation & Setup

- **[Quick Start Guide](setup/QUICKSTART.md)** - Step-by-step setup for new computers
- **[Python Version Check](setup/check_python.sh)** - Diagnostic script for Python environment
- **[Upgrade Python on macOS](setup/UPGRADE_PYTHON_MAC.md)** - Safe Python upgrade guide
- **[Why Different Python Versions?](setup/WHY_DIFFERENT_PYTHON_VERSIONS.md)** - Understanding Python across multiple Macs

## User Guides

- **[README](../README.md)** - Main documentation with feature overview
- **[TUI Guide](../TUI_GUIDE.md)** - Interactive terminal UI documentation
- **[Changelog](../changelog.md)** - Version history and release notes

## Developer Documentation

- **[Development Guide](../DEVELOPMENT.md)** - Contributing and development setup
- **[Architecture Decisions](../DECISIONS.md)** - Key design decisions
- **[Lessons Learned](../LESSONS.md)** - Development insights
- **[Social Contract](../SOCIAL_CONTRACT.md)** - Development principles and workflow
- **[Vision](../vision.md)** - Project goals and roadmap

## Project Analysis & Quality

- **[Evaluation Report](EVALUATION_REPORT.md)** - Comprehensive project evaluation (tests, code quality, docs)
- **[Test Coverage Analysis](TEST_COVERAGE_ANALYSIS.md)** - Detailed test coverage breakdown

## Release Information

- **[Release Notes v1.6](../RELEASE_NOTES_v1.6.md)** - Latest release details
- **[Release Checklist](../RELEASE_CHECKLIST_v1.6.md)** - Release process template

## Quick Reference

### Installation Commands

```bash
# Quick install
./INSTALL.sh

# Or manual
pip3 install -e ".[tui]"

# With virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e ".[tui]"
```

### Common Commands

```bash
# CLI mode
nexus-roller 10                    # Roll 10 dice
nexus-roller 8 --explode y         # With explosions
nexus-roller 8 --mode fast         # Fast heuristic mode

# TUI mode
nexus-roller-tui                   # Launch interactive interface

# Simulation
nexus-roller 8 --simulate 10000    # Run Monte Carlo simulation
```

## File Structure

```
nexus_roller/
├── README.md                      # Main documentation
├── TUI_GUIDE.md                   # TUI user guide
├── DEVELOPMENT.md                 # Developer guide
├── changelog.md                   # Version history
├── vision.md                      # Project vision
├── INSTALL.sh                     # Installation script
│
├── docs/
│   ├── DOCUMENTATION_INDEX.md     # This file
│   └── setup/
│       ├── QUICKSTART.md          # New computer setup
│       ├── UPGRADE_PYTHON_MAC.md  # Python upgrade guide
│       ├── WHY_DIFFERENT_PYTHON_VERSIONS.md
│       └── check_python.sh        # Python diagnostic
│
├── DECISIONS.md                   # Architecture decisions
├── LESSONS.md                     # Lessons learned
├── SOCIAL_CONTRACT.md             # Development principles
├── RELEASE_NOTES_v1.6.md          # Release notes
└── RELEASE_CHECKLIST_v1.6.md      # Release checklist
```

## Support

- **Issues**: Check existing documentation first
- **Questions**: See [DEVELOPMENT.md](../DEVELOPMENT.md) for contributing
- **Bugs**: Review [LESSONS.md](../LESSONS.md) for known issues and solutions
