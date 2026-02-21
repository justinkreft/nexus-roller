#!/bin/bash
# Quick Install Script for Nexus Roller
# Run this on a new computer to get up and running fast

set -e  # Exit on error

echo "🎲 Nexus Roller - Quick Install"
echo "================================"
echo ""

# Check if we're in the right directory
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Error: pyproject.toml not found!"
    echo ""
    echo "You need to run this script from the nexus_roller directory."
    echo "Try this:"
    echo "  cd nexus_roller"
    echo "  ./INSTALL.sh"
    echo ""
    exit 1
fi

echo "✓ Found pyproject.toml (in correct directory)"

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Found Python $PYTHON_VERSION"

# Check if version is 3.10+
MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]; }; then
    echo "❌ Python 3.10 or higher required (found $PYTHON_VERSION)"
    exit 1
fi

echo ""
echo "Choose installation method:"
echo "  1) Quick install (system-wide or current environment)"
echo "  2) Virtual environment (recommended, isolated)"
echo ""
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        echo ""
        echo "📦 Installing Nexus Roller with TUI support..."
        pip3 install -e ".[tui]"
        ;;
    2)
        echo ""
        echo "🔧 Creating virtual environment..."
        python3 -m venv venv

        echo "📦 Activating and installing..."
        source venv/bin/activate
        pip install --upgrade pip
        pip install -e ".[tui]"

        echo ""
        echo "💡 To use Nexus Roller in the future, first activate the virtual environment:"
        echo "   source venv/bin/activate"
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

echo ""
echo "🧪 Testing installation..."

# Find where pip installed the scripts
SCRIPT_LOC=$(python3 -c "import sys; print(sys.prefix + '/bin')" 2>/dev/null)

if command -v nexus-roller &> /dev/null; then
    echo "✓ nexus-roller command available in PATH"
    NEXUS_LOC=$(which nexus-roller)
    echo "  Location: $NEXUS_LOC"
else
    echo "⚠️  nexus-roller not found in PATH"
    if [ -f "$SCRIPT_LOC/nexus-roller" ]; then
        echo "  Found at: $SCRIPT_LOC/nexus-roller"
        echo "  But $SCRIPT_LOC is not in your PATH"
        echo ""
        echo "  To fix, add this to your ~/.zshrc (or ~/.bash_profile):"
        echo "    export PATH=\"$SCRIPT_LOC:\$PATH\""
        echo ""
        echo "  Or run commands with full path:"
        echo "    $SCRIPT_LOC/nexus-roller 10"
    fi
fi

if command -v nexus-roller-tui &> /dev/null; then
    echo "✓ nexus-roller-tui command available in PATH"
else
    echo "⚠️  nexus-roller-tui not found in PATH"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "Quick start:"
echo "  nexus-roller 10           # CLI mode: roll 10 dice"
echo "  nexus-roller-tui          # TUI mode: interactive interface"
echo "  nexus-roller --help       # See all options"
echo ""
echo "📚 Documentation: docs/DOCUMENTATION_INDEX.md"
echo ""
