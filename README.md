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
```

### Configuration & Themes

```bash
# Change theme
mmcli theme cyberpunk
mmcli theme macos

# View config
mmcli config get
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

# Migrate existing notes
mmcli encryption migrate

# Disable (for new notes)
mmcli encryption disable
```

## Data Location

- **Database**: `~/.memorynote/memorynote.db` (SQLite)
- **Config**: `~/.memorynote/config.json`

## License

MIT
