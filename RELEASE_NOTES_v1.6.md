# Release Notes - Nexus Roller v1.6

**Release Date:** February 20, 2026
**Release Name:** TUI Session Features

---

## What's New

Version 1.6 brings a major enhancement to the Terminal User Interface (TUI), transforming it from a simple roll viewer into a comprehensive session tracker with history, statistics, and improved discoverability.

### 🎯 Key Features

#### Session History
Never lose track of your rolls again! The new history panel shows all rolls from your current session:

- **Automatic Tracking**: Every roll is recorded with timestamp, dice count, and results
- **Compact Display**: See up to 20 recent rolls at a glance
- **Explosion Indicators**: Rolls that exploded are marked with 💥
- **Success Deltas**: See how many additional successes you gained from explosions
- **Scrollable**: Access up to 100 rolls in memory

**Example History Entry:**
```
14:30 10d → 5s (E)       # Basic roll: 10 dice, 5 successes, Exact mode
14:28 8d → 3s+2 (E) 💥   # Explosion: gained 2 additional successes
```

#### Session Statistics
Get insights into your rolling patterns with real-time statistics:

- **Total Rolls**: How many times you've rolled this session
- **Average Successes**: Your mean success rate across all rolls
- **Best/Worst**: Track your highest and lowest rolls
- **Explosion Rate**: Percentage of rolls that triggered explosions

**Example Stats Panel:**
```
Session Stats
─────────────
Rolls: 15
Avg Success: 4.2
Best: 8  Worst: 2
Explosions: 60% (9/15)
```

#### Help Screen
New to the TUI? Press `H` or `?` anytime to see all available keyboard shortcuts in a clear, centered overlay.

#### Panel Toggle
Need more screen space? Press `S` to collapse the stats/history panel. Your data is preserved and reappears when you toggle it back.

---

## User Experience Improvements

### Before v1.6
- Make a roll → See results
- Make another roll → Previous roll lost
- No way to compare results or track patterns
- Must remember keyboard shortcuts

### With v1.6
- Make a roll → See results + added to history
- Make another roll → All previous rolls preserved
- Statistics show your performance trends
- Press `H` to see all shortcuts anytime
- Toggle stats panel for optimal workspace

---

## New Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `S` | Toggle stats/history panel |
| `H` | Show help screen |
| `?` | Show help screen (alternate) |

**All existing shortcuts still work:**
- `R` - Roll dice
- `C` - Clear results
- `Q` - Quit

---

## Technical Details

### What Changed
- **Layout**: Expanded from 2 to 3 columns (Controls | Results | Stats/History)
- **Line Count**: TUI implementation grew from 531 to 832 lines (+301 lines)
- **Test Coverage**: Added 23 new tests (42 total, all passing)
- **Memory**: ~10-50KB additional for session data (minimal impact)

### What Didn't Change
- All CLI functionality unchanged
- No breaking changes to existing workflows
- Same solver performance and accuracy
- Zero regressions in existing features

---

## Upgrading

### Requirements
- Python 3.10+ (unchanged)
- Textual library (same as v1.5)

### Installation
```bash
# If upgrading from v1.5
cd nexus_roller
git pull origin main

# TUI still requires textual
pip install textual

# Launch updated TUI
python3 nexus_roller_tui.py
```

### Migration Notes
- No configuration changes needed
- No data migration required (sessions are ephemeral)
- All existing commands and shortcuts work unchanged

---

## Use Cases

### Combat Tracking
"I need to roll initiative for 6 NPCs with varying dice pools."

**Before**: Make 6 rolls, write each down manually
**Now**: Make 6 rolls, check history panel to see all results at once

### Session Analysis
"I want to know if explosions are worth it for my character build."

**Before**: Track rolls externally in spreadsheet
**Now**: Check stats panel to see explosion rate and average successes

### Learning the Tool
"What keyboard shortcuts are available?"

**Before**: Check documentation or README
**Now**: Press `H` to see help screen instantly

---

## Known Limitations

- Session data is not saved to disk (resets on app restart)
- History limited to last 100 rolls (older entries auto-trimmed)
- Stats panel width is fixed at 50 characters when expanded

These limitations may be addressed in future releases. See "Planned Features" in TUI_GUIDE.md.

---

## Documentation

Updated documentation includes:

- **TUI_GUIDE.md**: Comprehensive guide with new sections for session features
- **README.md**: Updated TUI feature list and keyboard shortcuts
- **changelog.md**: Full technical changelog
- **TUI_ENHANCEMENTS_SUMMARY.md**: Implementation details
- **TUI_BEFORE_AFTER.md**: Visual before/after comparisons

---

## Testing

This release includes extensive testing:

- **42 unit tests** covering all TUI functionality (all passing)
- **23 new tests** specifically for session features:
  - History tracking and display
  - Statistics calculation accuracy
  - Help screen functionality
  - Panel toggle state management
  - Widget presence verification
  - App state management

Manual testing guide available in `MANUAL_TEST_TUI_ENHANCEMENTS.md`.

---

## Credits

This enhancement was implemented based on user feedback and the project roadmap outlined in `vision.md`. The TUI evolution follows the philosophy of progressive enhancement: start simple, add context, improve discoverability.

---

## Looking Ahead

Future TUI enhancements under consideration:

- Session persistence (save/load to file)
- History export to CSV/JSON
- Distribution histograms
- Simulation mode integration
- Bookmarking favorite rolls

See `vision.md` and TUI_GUIDE.md "Planned Features" for the full roadmap.

---

## Feedback

Found a bug? Have a feature request?

- Report issues on GitHub with `[TUI]` prefix
- Check TUI_GUIDE.md for troubleshooting
- Review MANUAL_TEST_TUI_ENHANCEMENTS.md for verification steps

---

## Summary

Version 1.6 transforms the Nexus Roller TUI from a simple roll viewer into a full-featured session tracker. With history, statistics, help screens, and toggleable panels, you can now track patterns, compare results, and work more efficiently—all without leaving the terminal.

**Upgrade today and experience the difference!**

```bash
python3 nexus_roller_tui.py
# Press H for help
# Press S to toggle stats
# Roll away!
```

---

**Version**: 1.6
**Release Date**: 2026-02-20
**Compatibility**: Python 3.10+, Textual 8.0.0+
**Status**: Stable
