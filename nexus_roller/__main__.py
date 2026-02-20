"""
CLI entry point for running nexus_roller as a module.

Usage: python3 -m nexus_roller [args]
"""

import sys
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
