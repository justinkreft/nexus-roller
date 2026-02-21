# Safely Upgrade Python on macOS

This guide helps you install Python 3.12 (or newer) on your Mac **without breaking** your system Python or existing projects.

## ⚠️ Important Rules

1. **Never uninstall system Python** - macOS needs it for system tools
2. **Install alongside** - Multiple Python versions can coexist safely
3. **Use Homebrew** - Safest method for Mac

---

## Step 1: Check Current Python Version

```bash
python3 --version
```

If you see Python 3.10 or higher, you're already good! Skip to Step 5.

If you see Python 3.9 or older, continue with the upgrade.

---

## Step 2: Install Homebrew (if you don't have it)

Check if you have Homebrew:
```bash
brew --version
```

If not installed, install it:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Follow the on-screen instructions (may need to add to PATH).

---

## Step 3: Install Python 3.12 with Homebrew

```bash
# Install Python 3.12
brew install python@3.12

# Or install the latest version (currently 3.13)
brew install python3
```

This installs Python **alongside** your current version. It doesn't replace anything.

---

## Step 4: Make the New Python Your Default

### Option A: Update Shell Configuration (Recommended)

**For zsh (default on modern macOS):**
```bash
# Add to ~/.zshrc
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

**For bash:**
```bash
# Add to ~/.bash_profile
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.bash_profile
source ~/.bash_profile
```

### Option B: Use Aliases (Temporary)

```bash
# In your shell config (~/.zshrc or ~/.bash_profile)
alias python3='/opt/homebrew/bin/python3'
alias pip3='/opt/homebrew/bin/pip3'
```

---

## Step 5: Verify the New Version

```bash
# Check which Python you're using
which python3
# Should show: /opt/homebrew/bin/python3 (on Apple Silicon)
#          or: /usr/local/bin/python3 (on Intel)

# Verify version
python3 --version
# Should show: Python 3.12.x or 3.13.x
```

---

## Step 6: Install Nexus Roller

Now that you have Python 3.10+, install nexus_roller:

```bash
cd ~/Dropbox/nexus_roller  # or wherever Dropbox synced it
./INSTALL.sh
```

---

## Troubleshooting

### "Python 3 is already installed"
If Homebrew says Python is already installed:
```bash
# Upgrade to latest version
brew upgrade python3
```

### "Still showing old Python version"
```bash
# Unlink old version and link new one
brew unlink python@3.9  # or whatever old version
brew link python@3.12
```

### "Command not found: brew"
If Homebrew isn't in your PATH after installation:
```bash
# For Apple Silicon (M1/M2/M3)
eval "$(/opt/homebrew/bin/brew shellenv)"

# For Intel Macs
eval "$(/usr/local/bin/brew shellenv)"
```

### "Want to use both old and new Python"
Both can coexist! Use specific versions:
```bash
python3.9 --version   # Old version
python3.12 --version  # New version
python3 --version     # Default (whichever is first in PATH)
```

---

## What About pyenv? (Alternative Approach)

If you manage multiple Python projects, consider `pyenv` for version management:

```bash
# Install pyenv
brew install pyenv

# Install Python 3.12
pyenv install 3.12.0

# Set global default
pyenv global 3.12.0

# Or set per-directory
cd ~/Dropbox/nexus_roller
pyenv local 3.12.0
```

Add to shell config:
```bash
# Add to ~/.zshrc
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init --path)"' >> ~/.zshrc
source ~/.zshrc
```

---

## Safety Checklist

Before upgrading:
- [ ] Checked current Python version: `python3 --version`
- [ ] Have Homebrew installed: `brew --version`
- [ ] Backed up important projects (optional but recommended)

After upgrading:
- [ ] New Python works: `python3 --version` shows 3.10+
- [ ] pip works: `pip3 --version`
- [ ] Can install packages: `pip3 install textual`
- [ ] Old projects still work (if you use venv, they're isolated)

---

## Quick Command Summary

```bash
# Install Python 3.12 via Homebrew
brew install python@3.12

# Update PATH
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Verify
python3 --version

# Install nexus_roller
cd ~/Dropbox/nexus_roller
./INSTALL.sh
```

---

## Why This Is Safe

1. **System Python untouched** - macOS system tools continue to work
2. **PATH-based** - Your shell uses the first Python it finds in PATH
3. **Reversible** - Can switch back by changing PATH order
4. **Virtual environments** - Old projects using venv are isolated and unaffected
5. **Homebrew managed** - Easy to update or uninstall: `brew uninstall python@3.12`

You can always run the old Python explicitly if needed: `/usr/bin/python3` (system Python)
