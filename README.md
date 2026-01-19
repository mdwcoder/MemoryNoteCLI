# MemoryNoteCLI

A beautiful, cross-platform CLI tool for quick note-taking, featuring themes, local SQLite storage, encryption support, and a serverless web view.

![MemoryNoteCLI](https://via.placeholder.com/800x400?text=MemoryNoteCLI+Terminal+UI)

## Features

- **Quick Capture**: Save notes instantly (`mmcli my-idea "Buy milk"`).
- **Clipboard Integration**: Save from clipboard (`mmcli clipboard todo`).
- **Large Notes**: Open your favorite editor for long texts (`mmcli large journal`).
- **Organization**: Categories are automatically normalized (e.g., "Work Stuff" -> "workstuff").
- **Beautiful UI**: Powered by [Rich](https://github.com/Textualize/rich) with multiple themes (minimal, terminal, cyberpunk, macos).
- **Encryption**: Optional encryption using SSH keys (via `age`).
- **Web View**: View your notes in a browser without running a server.
- **Search**: Fast local search.

## Installation

### Linux / macOS

```bash
curl -fsSL https://raw.githubusercontent.com/Antigravity/MemoryNoteCLI/main/scripts/install.sh | sh
```
*Note: Ensure `~/.local/bin` is in your PATH.*

### Windows (PowerShell)

```powershell
./scripts/install.ps1
```

## Usage

### Basics

```bash
# Save a note
mmcli idea "Build a spaceship"

# Save from clipboard
mmcli clipboard links

# List notes
mmcli list
mmcli list idea

# Show last 5 notes
mmcli last 5

# Search
mmcli search "spaceship"
mmcli search --tag urgent

# Diagnostics
mmcli doctor
```

### Advanced Features (v1.1)

```bash
# Pinning
mmcli pin 12
mmcli unpin 12
mmcli list --pinned

# Tags
mmcli add ideas "New Project" --tags "work,urgent"
mmcli tag add 12 "review"
mmcli tag remove 12 "urgent"

# Copy to Clipboard
mmcli copy 12

# Export / Import
mmcli export -o backup.json
mmcli import backup.json --merge
```

### Configuration & Themes

```bash
# Change theme (shortcut)
mmcli theme cyberpunk

# Get/Set config
mmcli config get
mmcli config get theme
mmcli config set max_note_bytes 32000
mmcli config set theme macos
```

### Web View

Generates a static HTML file with your notes and opens it:

```bash
mmcli web-view
```

### Encryption

Requires `age` to be installed.

```bash
# Enable encryption (detects ~/.ssh keys or generates new one)
mmcli encryption enable

# Check status
mmcli encryption status

# Migrate existing notes
mmcli encryption migrate --to encrypted
mmcli encryption migrate --to plaintext

# Disable (for new notes)
mmcli encryption disable
```

- **Database**: `~/.memorynote/memorynote.db` (SQLite)
- **Config**: `~/.memorynote/config.json`

## Troubleshooting

### `mmcli: command not found`
Ensure `~/.local/bin` is in your PATH. Add `export PATH=$PATH:~/.local/bin` to your shell config.

### Clipboard errors
Install `xclip` or `wl-clipboard` (Linux). Windows/macOS work out of the box.

### Encryption issues
Run `mmcli doctor` to check if `age` is installed and detected.
Install age:
- Linux: `sudo apt install age` or `brew install age`
- macOS: `brew install age`
- Windows: `winget install FiloSottile.age`

### Diagnostics
Run the built-in doctor command to check system health:
```bash
mmcli doctor
```

## License

MIT
