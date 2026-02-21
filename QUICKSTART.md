# Quick Start - New Computer Setup

If you're setting up nexus_roller on a new computer, follow these steps:

## 1. Navigate to the Directory

```bash
cd nexus_roller
```

If you cloned from git:
```bash
git clone <your-repo-url>
cd nexus_roller
```

## 2. Verify You're in the Right Place

You should see these files:
```bash
ls
# Should show: pyproject.toml, INSTALL.sh, README.md, nexus_roller/, etc.
```

## 3. Install

Choose one method:

### Method A: Install Script (Easiest)
```bash
./INSTALL.sh
```

### Method B: Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate     # Windows

# Install with TUI support
pip install -e ".[tui]"
```

### Method C: Quick Install (System-wide)
```bash
pip3 install -e ".[tui]"
```

## 4. Test It Works

```bash
nexus-roller 10          # Roll 10 dice
nexus-roller-tui         # Launch interactive TUI
```

## Common Errors

### "No such file or directory"
- **Cause**: You're not in the nexus_roller directory
- **Fix**: Run `cd nexus_roller` first, then verify with `ls pyproject.toml`

### "command not found: nexus-roller"
- **Cause**: Not installed yet, or need to restart terminal
- **Fix**: Run the install command again, or close and reopen your terminal

### "Python version too old"
- **Cause**: Need Python 3.10 or higher
- **Fix**: Install newer Python from python.org or use homebrew: `brew install python@3.12`

### "venv not found" (Windows)
- **Cause**: venv module not included in your Python install
- **Fix**: Use Method C (system-wide install) instead

## After Installation

If you used a virtual environment, remember to activate it each time:
```bash
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

Then you can use the commands:
```bash
nexus-roller 10
nexus-roller-tui
```

## Full Documentation

- **README.md**: Complete feature documentation
- **TUI_GUIDE.md**: Interactive TUI interface guide
- **DEVELOPMENT.md**: Contributing and development setup
