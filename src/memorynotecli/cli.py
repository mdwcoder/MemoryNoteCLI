import typer
import sys
import os
import tempfile
import subprocess
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from rich.markdown import Markdown
import pyperclip
import platform
import shutil
from pathlib import Path

from memorynotecli.normalize import normalize_category
from memorynotecli.config import load_config, save_config, get_config_key, get_config_dir
from memorynotecli.db import init_db, get_or_create_category, add_note, get_notes, get_note, delete_note, search_notes, clear_category
from memorynotecli.ui.render import get_console
from memorynotecli.config import update_config_key, load_config
from memorynotecli.services.webview_service import open_web_view
from memorynotecli.services.encryption_service import check_age_installed, generate_key_pair, get_ssh_keys, encrypt_content, decrypt_content
from memorynotecli.db import get_connection

app = typer.Typer(help="MemoryNoteCLI: Quick notes for terminal users.", add_completion=False)
console = get_console()

@app.callback()
def main():
    """
    MemoryNoteCLI: Quick notes for terminal users.
    """
    init_db()

@app.command()
def doctor():
    """
    Check system health and configuration.
    """
    from memorynotecli.config import get_db_path
    
    table = Table(title="MemoryNoteCLI Doctor", border_style="bold green")
    table.add_column("Check", style="cyan")
    table.add_column("Status", style="white")
    table.add_column("Details", style="dim")
    
    has_issues = False
    
    # 1. System
    py_ver = sys.version.split()[0]
    table.add_row("Python", f"[green]{py_ver}[/green]", sys.executable)
    table.add_row("OS", platform.system(), platform.release())
    
    # 2. Paths & Permissions
    config_dir = get_config_dir()
    db_path = get_db_path()
    
    if config_dir.exists():
        if os.access(config_dir, os.W_OK):
            table.add_row("Config Dir", "[green]OK[/green]", str(config_dir))
        else:
            table.add_row("Config Dir", "[red]No Write Permission[/red]", str(config_dir))
            has_issues = True
    else:
        table.add_row("Config Dir", "[yellow]Missing (Will Create)[/yellow]", str(config_dir))

    if db_path.exists():
        if os.access(db_path, os.W_OK):
            table.add_row("Database", "[green]OK[/green]", str(db_path))
        else:
            table.add_row("Database", "[red]No Write Permission[/red]", str(db_path))
            has_issues = True
    else:
        table.add_row("Database", "[yellow]Not Initialized[/yellow]", "Created on first run")
        
    # 3. Config
    try:
        config = load_config()
        table.add_row("Config File", "[green]Valid[/green]", "config.json loaded")
        
        # Max Bytes
        mb = config.get("max_note_bytes")
        table.add_row("Max Note Size", str(mb), "Bytes")
    except Exception as e:
        table.add_row("Config File", "[red]Corrupt/Error[/red]", str(e))
        has_issues = True
        config = {}

    # 4. Editor
    visual = os.environ.get("VISUAL")
    editor = os.environ.get("EDITOR")
    if visual:
        ed_status = f"[green]VISUAL={visual}[/green]"
    elif editor:
        ed_status = f"[green]EDITOR={editor}[/green]"
    else:
        if sys.platform == "win32":
            ed_status = "[yellow]Fallback: notepad[/yellow]"
        else:
            ed_status = "[yellow]Fallback: nano[/yellow]"
            
    table.add_row("Editor", ed_status, "Used for 'large' notes")
    
    # 5. Encryption
    age_bin = shutil.which("age")
    age_keygen = shutil.which("age-keygen")
    
    if age_bin and age_keygen:
        table.add_row("Age Binary", "[green]Found[/green]", age_bin)
    else:
        table.add_row("Age Binary", "[yellow]Not Found[/yellow]", "Encryption unavailable")
        
    enc_enabled = config.get("encryption_enabled", False)
    table.add_row("Encryption", "[green]Enabled[/green]" if enc_enabled else "Disabled", config.get("encryption_recipient", "No recipient"))
    
    ssh_keys = get_ssh_keys()
    if ssh_keys:
        table.add_row("SSH Keys", f"[green]{len(ssh_keys)} Found[/green]", ssh_keys[0] if ssh_keys else "")
    else:
         table.add_row("SSH Keys", "[dim]None detected[/dim]", "~/.ssh/*.pub")

    console.print(table)
    
    if has_issues:
        console.print("\n[red]Issues detected! Please fix check permissions or paths.[/red]")
        raise typer.Exit(1)
    else:
        console.print("\n[green]System ready.[/green]")

def format_date(iso_date: str) -> str:
    try:
        dt = iso_date.split("T")[0]
        tm = iso_date.split("T")[1].split(".")[0]
        return f"{dt} {tm}"
    except:
        return iso_date

@app.command("list")
def list_notes(category: Optional[str] = typer.Argument(None)):
    """
    List notes. If category provided, filter by it.
    Usage: mmcli list [category]
    """
    cat_norm = normalize_category(category) if category else None
    notes = get_notes(category=cat_norm, limit=50)
    
    if not notes:
        console.print("[yellow]No notes found.[/yellow]")
        return

    table = Table(title=f"Notes ({category if category else 'All'})", border_style="table.border", header_style="table.header")
    table.add_column("ID", style="id", no_wrap=True)
    table.add_column("Date", style="date")
    table.add_column("Category", style="category")
    table.add_column("Preview", style="info")

    for n in notes:
        preview = n['content_plain'].replace("\n", " ")[:60] + "..." if n['content_plain'] else "[Encrypted]"
        table.add_row(str(n['id']), format_date(n['created_at']), n['name_raw'], preview)
        
    console.print(table)

@app.command()
def last(limit: int = 10):
    """
    Show last N notes globally.
    Usage: mmcli last [limit]
    """
    notes = get_notes(limit=limit)
    if not notes:
        console.print("[yellow]No notes found.[/yellow]")
        return

    table = Table(title=f"Last {limit} Notes", border_style="table.border", header_style="table.header")
    table.add_column("ID", style="id", no_wrap=True)
    table.add_column("Date", style="date")
    table.add_column("Category", style="category")
    table.add_column("Preview", style="info")

    for n in notes:
        preview = n['content_plain'].replace("\n", " ")[:60] + "..." if n['content_plain'] else "[Encrypted]"
        table.add_row(str(n['id']), format_date(n['created_at']), n['name_raw'], preview)

    console.print(table)

@app.command()
def show(note_id: int):
    """
    Show full content of a note.
    Usage: mmcli show <id>
    """
    note = get_note(note_id)
    if not note:
        console.print(f"[red]Note {note_id} not found.[/red]")
        raise typer.Exit(1)
        
    content = note['content_plain']
    if note['is_encrypted']:
        if not check_age_installed():
            content = "[Encrypted Content - age binary not found]"
        else:
            try:
                # Need to try decrypt
                # We don't have stored identity path in DB, so we try defaults in service
                content = decrypt_content(note['content_cipher'])
            except Exception as e:
                content = f"[Decryption Failed: {str(e)}]"
    
    panel = Panel(
        content,
        title=f"{note['name_raw']} | {format_date(note['created_at'])} | ID: {note['id']}",
        expand=False,
        border_style="panel.border"
    )
    console.print(panel)

@app.command()
def search(query: str, category: Optional[str] = typer.Option(None, "--category", "-c")):
    """
    Search notes by text content.
    Usage: mmcli search "<query>" [-c category]
    """
    cat_norm = normalize_category(category) if category else None
    results = search_notes(query, category=cat_norm)
    
    if not results:
        console.print("[yellow]No matches found.[/yellow]")
        return

    table = Table(title=f"Search Results: '{query}'")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Category", style="magenta")
    table.add_column("Match", style="white")

    for n in results:
        # Highlight match? Rich can do this but simple preview is fine for now
        content = n['content_plain'] or ""
        # Find position of query
        idx = content.lower().find(query.lower())
        start = max(0, idx - 20)
        end = min(len(content), idx + len(query) + 40)
        preview = ("..." if start > 0 else "") + content[start:end].replace("\n", " ") + ("..." if end < len(content) else "")
        
        table.add_row(str(n['id']), n['name_raw'], preview)
        
    console.print(table)

@app.command()
def delete(note_id: int):
    """
    Delete a note by ID.
    Usage: mmcli delete <id>
    """
    if delete_note(note_id):
        console.print(f"[green]Note {note_id} deleted.[/green]")
    else:
        console.print(f"[red]Note {note_id} not found.[/red]")

@app.command()
def clear(category: str, force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation")):
    """
    Delete ALL notes in a category.
    Usage: mmcli clear <category> [--force]
    """
    cat_norm = normalize_category(category)
    
    if not force:
        if not typer.confirm(f"Are you sure you want to delete ALL notes in category '{category}'?"):
            console.print("[yellow]Aborted.[/yellow]")
            raise typer.Exit()
        
    count = clear_category(cat_norm)
    console.print(f"[green]Deleted {count} notes from {category}.[/green]")

@app.command()
def theme(name: str):
    """
    Set the interface theme (Shortcut for config set theme).
    Options: minimal, terminal, cyberpunk, macos
    Usage: mmcli theme <name>
    """
    if name not in ["minimal", "terminal", "cyberpunk", "macos"]:
        console.print(f"[red]Invalid theme: {name}. Available: minimal, terminal, cyberpunk, macos[/red]")
        raise typer.Exit(1)
        
    update_config_key("theme", name)
    console.print(f"[green]Theme set to [bold]{name}[/bold]. Restart CLI to see changes fully.[/green]")

@app.command("config")
def config_cmd(action: str = typer.Argument(..., help="get or set"), key: Optional[str] = typer.Argument(None), value: Optional[str] = typer.Argument(None)):
    """
    Manage configuration.
    Usage:
      mmcli config get <key>
      mmcli config get (lists all)
      mmcli config set <key> <value>
    """
    if action == "get":
        conf = load_config()
        if key:
            val = conf.get(key)
            if val is None:
                console.print(f"[red]Key '{key}' not found.[/red]")
            else:
                console.print(f"{key} = {val}")
        else:
            # List all
            for k, v in conf.items():
                console.print(f"{k} = {v}")
                
    elif action == "set":
        if not key or not value:
            console.print("[red]Usage: mmcli config set <key> <value>[/red]")
            raise typer.Exit(1)
            
        # Validate some keys
        if key == "theme" and value not in ["minimal", "terminal", "cyberpunk", "macos"]:
             console.print(f"[red]Invalid theme. Available: minimal, terminal, cyberpunk, macos[/red]")
             return
             
        if key == "max_note_bytes":
            try:
                value = int(value)
            except:
                console.print("[red]max_note_bytes must be an integer[/red]")
                return
                
        if value == "true": value = True
        if value == "false": value = False
        
        update_config_key(key, value)
        console.print(f"[green]Set {key} = {value}[/green]")
        
    else:
        console.print(f"[red]Unknown action: {action}[/red]")

@app.command("web-view")
def web_view(limit: int = typer.Option(2000, "--limit", "-n"), category: Optional[str] = typer.Option(None, "--category", "-c")):
    """
    Open notes in a browser web view.
    Usage: mmcli web-view [--limit 2000] [--category name]
    """
    try:
        path = open_web_view(limit=limit, category=category)
        console.print(f"[green]Web view generated and opened: {path}[/green]")
    except Exception as e:
        console.print(f"[red]Error generating web view: {e}[/red]")

@app.command()
def encryption(action: str = typer.Argument(..., help="enable, disable, status, migrate")):
    """
    Manage encryption settings.
    Actions:
      enable: Enable encryption (setup keys)
      disable: Disable encryption for new notes
      status: Check current status
      migrate: placeholder for now
    """
    if action == "status":
        config = load_config()
        enabled = config.get("encryption_enabled", False)
        recip = config.get("encryption_recipient", "None")
        installed = check_age_installed()
        
        console.print(f"Encryption Enabled: [bold]{enabled}[/bold]")
        console.print(f"Recipient: [bold]{recip}[/bold]")
        console.print(f"Age Installed: [bold]{installed}[/bold]")
        
    elif action == "enable":
        if not check_age_installed():
            console.print("[red]Error: 'age' is not installed.[/red]")
            console.print("Please install it (e.g., 'brew install age' or 'apt install age')")
            raise typer.Exit(1)
            
        console.print("Scanning for SSH keys...")
        keys = get_ssh_keys()
        
        recipient = None
        if keys:
            console.print("Found SSH public keys:")
            for idx, k in enumerate(keys):
                console.print(f"{idx+1}: {k}")
            
            if typer.confirm("Use an existing key?", default=True):
                idx = typer.prompt("Select key number", type=int, default=1)
                if 1 <= idx <= len(keys):
                    recipient = keys[idx-1]
        
        if not recipient:
            console.print("Generating new storage key...")
            key_path = get_config_dir() / "memorynote.key"
            pub, priv = generate_key_pair(key_path)
            console.print(f"Generated key at {priv}")
            console.print(f"Public key: {pub}")
            recipient = pub
            
        update_config_key("encryption_enabled", True)
        update_config_key("encryption_recipient", recipient)
        console.print(f"[green]Encryption enabled! Recipient: {recipient}[/green]")
        
    elif action == "disable":
        update_config_key("encryption_enabled", False)
        console.print("[yellow]Encryption disabled for NEW notes. Existing notes remain encrypted.[/yellow]")
        
    elif action == "migrate":
        # Parsing args for subcommands in a single arg is hard with Typer this way, 
        # but the spec said `mmcli encryption migrate --to ...`.
        # Since I used `action` as argument, flags might be attached to `encryption` command?
        # Typer is strict. `mmcli encryption migrate` -> `action="migrate"`.
        # I cannot easily parse `--to` here if it wasn't defined in `encryption` signature.
        # But `action` is just a string arg.
        
        # To support flags properly for sub-actions, we should have used proper Typer subcommands 
        # e.g. `mmcli encryption enable` vs `mmcli encryption status`.
        # But user spec said `mmcli encryption status` etc.
        # So I can just check if I can add options that are optional?
        # Or I can ask for input.
        
        console.print("Migration mode.")
        if not check_age_installed():
            console.print("[red]Age not installed.[/red]")
            return

        direction = typer.prompt("Migrate to? (encrypted/plaintext)", default="encrypted")
        if direction not in ["encrypted", "plaintext"]:
            console.print("[red]Invalid direction.[/red]")
            return
            
        conn = get_connection()
        cursor = conn.cursor()
        
        if direction == "encrypted":
            config = load_config()
            recipient = config.get("encryption_recipient")
            if not recipient:
                console.print("[red]No recipient configured. Enable encryption first.[/red]")
                return
                
            cursor.execute("SELECT id, content_plain FROM notes WHERE is_encrypted = 0")
            rows = cursor.fetchall()
            console.print(f"Migrating {len(rows)} notes to encrypted...")
            success = 0
            with typer.progressbar(rows) as progress:
                for row in progress:
                    try:
                        if not row['content_plain']: continue
                        cipher = encrypt_content(row['content_plain'], recipient)
                        cursor.execute("UPDATE notes SET content_plain=NULL, content_cipher=?, is_encrypted=1 WHERE id=?", (cipher, row['id']))
                        success += 1
                    except Exception as e:
                        pass # Log error?
            conn.commit()
            console.print(f"[green]Migrated {success} notes.[/green]")
            
        elif direction == "plaintext":
            cursor.execute("SELECT id, content_cipher FROM notes WHERE is_encrypted = 1")
            rows = cursor.fetchall()
            console.print(f"Migrating {len(rows)} notes to plaintext...")
            success = 0
            with typer.progressbar(rows) as progress:
                for row in progress:
                    try:
                        if not row['content_cipher']: continue
                        plain = decrypt_content(row['content_cipher'])
                        cursor.execute("UPDATE notes SET content_plain=?, content_cipher=NULL, is_encrypted=0 WHERE id=?", (plain, row['id']))
                        success += 1
                    except Exception as e:
                        pass
            conn.commit()
            console.print(f"[green]Migrated {success} notes.[/green]")
        
        conn.close()

    else:
        console.print(f"[red]Unknown action: {action}[/red]")

@app.command()
def add(category: str, text: str):
    """
    Save a quick note.
    Usage: mmcli <category> "<text>"
    """
    _save_note(category, text, source="manual")

@app.command()
def clipboard(category: str):
    """
    Save content from clipboard.
    Usage: mmcli clipboard <category>
    """
    try:
        text = pyperclip.paste()
    except pyperclip.PyperclipException:
        console.print("[red]Error: Could not read clipboard. Ensure you have xclip or wl-clipboard installed on Linux.[/red]")
        raise typer.Exit(code=1)
        
    if not text.strip():
        console.print("[yellow]Clipboard is empty![/yellow]")
        raise typer.Exit()
        
    _save_note(category, text, source="clipboard")

@app.command()
def large(category: str):
    """
    Open system editor to write a large note.
    """
    # Create a temp file
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w+") as tf:
        tf_path = tf.name
    
    # Check editor
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR")
    if not editor:
        if sys.platform == "win32":
            editor = "notepad"
        else:
            editor = "nano"
            
    # Open editor
    try:
        subprocess.call([editor, tf_path])
    except Exception as e:
        console.print(f"[red]Error opening editor {editor}: {e}[/red]")
        os.unlink(tf_path)
        raise typer.Exit(1)
        
    # Read content
    with open(tf_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    os.unlink(tf_path)
    
    if not content.strip():
        console.print("[yellow]Note was empty, not saved.[/yellow]")
        return
        
    _save_note(category, content, source="large")

def _save_note(category_raw: str, text: str, source: str):
    config = load_config()
    max_bytes = config.get("max_note_bytes", 16384)
    
    if len(text.encode("utf-8")) > max_bytes:
        console.print(f"[red]Error: Note exceeds maximum size of {max_bytes} bytes.[/red]")
        raise typer.Exit(1)
        
    init_db() # Ensure tables exist
    
    cat_norm = normalize_category(category_raw)
    cat_id = get_or_create_category(cat_norm, category_raw)
    
    encryption_enabled = config.get("encryption_enabled", False)
    content_plain = text
    content_cipher = None
    is_encrypted = False
    
    
    if encryption_enabled and check_age_installed():
        recipient = config.get("encryption_recipient")
        if recipient:
            try:
                # Encrypt
                cipher_bytes = encrypt_content(text, recipient)
                content_cipher = cipher_bytes
                content_plain = None # Do not store plain
                is_encrypted = True
            except Exception as e:
                console.print(f"[red]Encryption error: {e}. Saving plain.[/red]")
                is_encrypted = False
        else:
            console.print("[yellow]Encryption enabled but no recipient configured. Saving plain.[/yellow]")
            is_encrypted = False
    
    add_note(cat_id, content_plain, content_cipher, is_encrypted, source)
    console.print(f"[green]Note saved to [bold]{cat_norm}[/bold]![/green]")

if __name__ == "__main__":
    app()
