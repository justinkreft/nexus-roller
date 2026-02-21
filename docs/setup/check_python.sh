#!/bin/bash
# Python Version Checker - Run on both Macs to compare

echo "╔══════════════════════════════════════╗"
echo "║  Python Environment Check            ║"
echo "╚══════════════════════════════════════╝"
echo ""

echo "📱 Computer Info:"
echo "  Hostname: $(hostname)"
echo "  macOS:    $(sw_vers -productVersion)"
echo "  Chip:     $(uname -m | sed 's/x86_64/Intel/' | sed 's/arm64/Apple Silicon/')"
echo ""

echo "🐍 Active Python:"
echo "  Location: $(which python3)"
echo "  Version:  $(python3 --version)"
echo ""

echo "📦 All Python Installations:"
if ls /usr/bin/python3* 2>/dev/null | grep -v config | grep -v w >/dev/null; then
    echo "  System Python:"
    ls -l /usr/bin/python3* 2>/dev/null | grep -v config | grep -v w | awk '{print "    " $9, "→", $11}'
fi

if ls /opt/homebrew/bin/python3* 2>/dev/null | grep -v config | grep -v w >/dev/null; then
    echo "  Homebrew (Apple Silicon):"
    ls -l /opt/homebrew/bin/python3* 2>/dev/null | grep -v config | grep -v w | awk '{print "    " $9, "→", $11}'
fi

if ls /usr/local/bin/python3* 2>/dev/null | grep -v config | grep -v w >/dev/null; then
    echo "  Homebrew (Intel):"
    ls -l /usr/local/bin/python3* 2>/dev/null | grep -v config | grep -v w | awk '{print "    " $9, "→", $11}'
fi
echo ""

echo "🍺 Homebrew:"
if command -v brew &> /dev/null; then
    echo "  Status:   ✓ Installed"
    echo "  Version:  $(brew --version | head -1)"
    echo "  Location: $(which brew)"
else
    echo "  Status:   ✗ Not installed"
fi
echo ""

echo "🔍 PATH Priority:"
echo "$PATH" | tr ':' '\n' | nl | grep -E '(homebrew|local/bin|usr/bin)' | head -5
echo ""

echo "✅ Nexus Roller Compatibility:"
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 10 ]; then
    echo "  🎉 Python $PYTHON_VERSION - Compatible! (need 3.10+)"
else
    echo "  ⚠️  Python $PYTHON_VERSION - TOO OLD (need 3.10+)"
    echo "  → See UPGRADE_PYTHON_MAC.md"
fi
echo ""
echo "════════════════════════════════════════"
