#!/bin/bash
# Run TUI with debug output captured

echo "Starting nexus_roller TUI with logging..."
echo "Errors will be saved to tui_debug.log"
echo ""

python3 nexus_roller_tui.py 2> tui_debug.log

echo ""
echo "TUI exited. Checking for errors..."
if [ -s tui_debug.log ]; then
    echo "=== ERRORS FOUND ==="
    cat tui_debug.log
else
    echo "✓ No errors logged"
fi
