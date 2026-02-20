#!/usr/bin/env python3
"""
Backward-compatible wrapper for nexus_roller CLI.

This script maintains compatibility with existing invocations like:
    ./nexus_roller.py 10
    python3 nexus_roller.py --mode exact

The actual implementation is now in the nexus_roller/ package.
For module usage: python3 -m nexus_roller
"""

import sys
from nexus_roller.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
