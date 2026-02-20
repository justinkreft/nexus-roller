#!/usr/bin/env python3
"""
Visual test - shows where explosion buttons should appear.
"""

from nexus_roller.tui import NexusRollerApp

print("TIP: To test explosion buttons in real TUI:")
print("=" * 60)
print("1. Launch: python3 nexus_roller_tui.py")
print("2. Enter dice count: 20 (more dice = better chance of 10s)")
print("3. Set 'Explosions' to: Ask each time")
print("4. Press R to roll")
print("5. Keep rolling until you get natural 10s")
print("6. Buttons appear at BOTTOM of left control panel")
print("7. Scroll down in control panel if needed")
print()
print("If you roll and DON'T see buttons:")
print("  - Check the result display for '⚠ Natural 10s detected'")
print("  - If you see that message, buttons should appear below")
print("  - Scroll in the left panel (control panel)")
print()
print("The buttons look like:")
print("  [Explode natural 10s?]")
print("  [Yes, Explode!] [No, Skip]")
print("=" * 60)
