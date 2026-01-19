#!/bin/sh
set -e

APP_DIR="$HOME/.memorynote"
REPO_DIR="$APP_DIR/memorynotecli"
VENV_DIR="$APP_DIR/venv"
BIN_DIR="$HOME/.local/bin"
REPO_URL="https://github.com/Antigravity/MemoryNoteCLI.git" # Placeholder URL

echo " Installing MemoryNoteCLI..."

# 1. Create Directories
mkdir -p "$APP_DIR"
mkdir -p "$BIN_DIR"

# 2. Clone/Update Repo
if [ -d "$REPO_DIR" ]; then
    echo "Updating existing repository..."
    cd "$REPO_DIR"
    git pull
else
    echo "Cloning repository..."
    # If the user is running this from a local directory (e.g. while testing), we might copy instead?
    # But usually this script is curled. 
    # For now, we assume user might want to clone from valid git. 
    # Since REPO_URL is placeholder, let's assume current dir if no argument.
    if [ -d ".git" ]; then
        cp -r . "$REPO_DIR"
    else
        # We need a real URL for a real installer. 
        # For this assignment, we use "." assuming installer is run from repo, 
        # OR we just warn.
        # Let's assume we are deploying the CURRENT checkout to ~/.memorynote for usage.
        cp -r "$(pwd)" "$REPO_DIR"
    fi
fi

# 3. Create Virtual Env
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# 4. Install Dependencies
echo "Installing dependencies..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -e "$REPO_DIR"

# 5. Create Shim
SHIM="$BIN_DIR/mmcli"
echo "Creating executable shim at $SHIM..."

cat > "$SHIM" <<EOF
#!/bin/sh
exec "$VENV_DIR/bin/mmcli" "\$@"
EOF

chmod +x "$SHIM"

# 6. Add to PATH
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "Warning: $BIN_DIR is not in your PATH. Add it to your shell config (.bashrc/.zshrc/etc)." ;;
esac

echo "Installation complete! Try running: mmcli --help"
