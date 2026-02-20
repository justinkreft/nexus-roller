#!/usr/bin/env python3
"""
Test script to verify TUI launches without errors.

This script imports and instantiates the TUI app without running it,
to catch any import or initialization errors.
"""

import sys

try:
    from nexus_roller.tui import NexusRollerApp

    # Create app instance
    app = NexusRollerApp()

    print("✓ TUI imports successful")
    print("✓ NexusRollerApp instantiated successfully")
    print("✓ Ready to launch")
    print()
    print("To run the TUI interactively:")
    print("  python3 nexus_roller_tui.py")
    print()
    print("Note: TUI requires a terminal with ANSI support.")

    sys.exit(0)

except ImportError as e:
    print(f"✗ Import error: {e}")
    print("\nMake sure textual is installed:")
    print("  pip install textual")
    sys.exit(1)

except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
