#!/bin/bash
set -e

# MemoryNoteCLI - Installation Script
# This script sets up the environment and adds the 'mmcli' alias to your shell.

APP_DIR="$HOME/.memorynote"
REPO_DIR="$APP_DIR/memorynotecli"
VENV_DIR="$APP_DIR/venv"
CURRENT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "---------------------------------------------"
echo "🚀 Installing MemoryNoteCLI..."
echo "---------------------------------------------"

# 1. Setup Application Directory
echo "[1/4] Setting up directory at $APP_DIR..."
mkdir -p "$APP_DIR"

# 2. Update/Clone Repository
# We copy the current directory (since we are running from the repo) to the hidden app dir
# to ensure it's persistent and self-contained.
echo "[2/4] Copying files..."
if [ -d "$REPO_DIR" ]; then
    rm -rf "$REPO_DIR"
fi
cp -r "$CURRENT_DIR" "$REPO_DIR"

# 3. Virtual Environment & Dependencies
echo "[3/4] Installing Python environment..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/pip" install --upgrade pip > /dev/null
"$VENV_DIR/bin/pip" install -e "$REPO_DIR" > /dev/null

# 4. Shell Integration
echo "[4/4] Configuring shell..."
MMCLI_EXEC="$VENV_DIR/bin/mmcli"
ALIAS_CMD="alias mmcli='$MMCLI_EXEC'"
COMMENT_START="# >>> MemoryNoteCLI >>>"
COMMENT_END="# <<< MemoryNoteCLI <<<"

# Detect Shell
SHELL_CFG=""
if [ -n "$ZSH_VERSION" ]; then
    SHELL_CFG="$HOME/.zshrc"
elif [ -n "$BASH_VERSION" ]; then
    SHELL_CFG="$HOME/.bashrc"
else
    # Fallback detection
    if [ "$SHELL" = "/bin/zsh" ] || [ "$SHELL" = "/usr/bin/zsh" ]; then
        SHELL_CFG="$HOME/.zshrc"
    elif [ "$SHELL" = "/bin/bash" ] || [ "$SHELL" = "/usr/bin/bash" ]; then
         SHELL_CFG="$HOME/.bashrc"
    fi
fi

if [ -z "$SHELL_CFG" ]; then
    echo "⚠️  Could not detect shell configuration file (.bashrc/.zshrc)."
    echo "   Please manually add this alias:"
    echo "   $ALIAS_CMD"
else
    # Check if alias already exists
    if grep -q "MemoryNoteCLI" "$SHELL_CFG"; then
        echo "   Configuration already exists in $SHELL_CFG. Updating..."
        # Simplistic update: we assume the block is at the end or we just append again?
        # A robust way is hard with just bash without sed mess. 
        # For this script, we'll inform user if it exists or just append if logic changes.
        # Ideally we'd remove the block first.
        # Let's try to be cleaner: only append if not strictly present in exact form?
        # Actually proper way:
        # We won't try to parse/delete lines to avoid destroying user config.
        # We will just append if NOT found.
        echo "   (Skipping append to avoid duplicates)"
    else
        echo "" >> "$SHELL_CFG"
        echo "$COMMENT_START" >> "$SHELL_CFG"
        echo "$ALIAS_CMD" >> "$SHELL_CFG"
        echo "$COMMENT_END" >> "$SHELL_CFG"
        echo "   ✅ Added alias to $SHELL_CFG"
    fi
fi

echo "---------------------------------------------"
echo "🎉 Installation Complete!"
echo "   Restart your terminal or run: source $SHELL_CFG"
echo "   Then try: mmcli --help"
echo "---------------------------------------------"
