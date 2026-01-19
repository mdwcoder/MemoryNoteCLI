# Decisions Log (MemoryNoteCLI)

## 1. Project Initialization
- **Date:** 2026-01-19
- **Decision:** Use Typer for CLI and Rich for UI.
- **Context:** User requested Python 3.9+ CLI with "beautiful" terminal UI.
- **Options Considered:**
    - `argparse` + `curses` (too low level, hard to maintain)
    - `Click` + `Colorama` (good, but Typer is more modern/type-safe wrapper)
    - `Typer` + `Rich` (Best combo for modern Python CLIs)
- **Final Decision:** Typer + Rich.
- **Consequences:** Dependency on `typer` and `rich`. Cleaner code, easy help generation.

## 2. Database Choice
- **Date:** 2026-01-19
- **Decision:** SQLite with standard `sqlite3` library.
- **Context:** Requirement for local persistence, single file, standard library preferred where possible.
- **Options Considered:**
    - `SQLAlchemy` (ORM overhead might be overkill for simple CLI, but safer)
    - `sqlite3` raw (Simplest, zero deps, fast startup)
    - `TinyDB` (JSON based, might get slow with thousands of notes)
- **Final Decision:** `sqlite3` standard library.
- **Consequences:** No external ORM dependency. Manual SQL query writing (but simple schema). fast startup.

## 3. Web View Architecture
- **Date:** 2026-01-19
- **Decision:** Serverless Static HTML with embedded JSON.
- **Context:** Requirement: "No server implementation". Client-side search.
- **Options Considered:**
    - Local `http.server` (Rejected by requirements)
    - Static HTML with data fetched from local file (CORS issues possible)
    - Static HTML with data INJECTED into `<script>` variable.
- **Final Decision:** Inject data directly into HTML template as a JS variable.
- **Consequences:** File size grows with notes (limit needed). Zero startup time. Works offline/universally.

## 4. Encryption Integration
- **Date:** 2026-01-19
- **Decision:** Use `age` binary via subprocess.
- **Context:** Requirement for secure encryption using SSH keys or equivalent.
- **Decision Final:** Wrap `age` command line tool. Support detection of existing SSH keys (prioritizing ed25519) and fallback to generated key.
- **Consequences:** Dependency on external `age` binary. CLI handles key management.

## 5. UI Themes
- **Date:** 2026-01-19
- **Decision:** Use `rich.theme.Theme` for consistent styling.
- **Context:** Need "beautiful" UI with switchable themes.
- **Decision Final:** Define themes in `ui/themes.py` mapping logical names (info, warning, etc.) to styles.
- **Consequences:** Easy to switch themes via config. Consistent look.

## 6. Installation Strategy
- **Date:** 2026-01-19
- **Decision:** Shim-based install in `~/.local/bin`.
- **Context:** Need to function after clone+install without activation.
- **Decision Final:** Create a shell script shim that calls the venv python executable directly.
- **Consequences:** User doesn't need to manually activate venv. PATH updates simpler.
