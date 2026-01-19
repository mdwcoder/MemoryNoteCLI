from rich.theme import Theme
from rich.style import Style

# 4 Themes: minimal, terminal, cyberpunk, macos

THEMES = {
    "minimal": Theme({
        "info": "dim white",
        "warning": "yellow",
        "error": "bold red",
        "success": "green",
        "table.header": "bold",
        "table.border": "none",
        "panel.border": "none",
        "category": "bold",
        "id": "dim",
        "date": "dim",
    }),
    "terminal": Theme({
        "info": "green",
        "warning": "yellow",
        "error": "bold red on white",
        "success": "bold green",
        "table.header": "bold green",
        "table.border": "green",
        "panel.border": "green",
        "category": "bold white",
        "id": "cyan",
        "date": "green",
    }),
    "cyberpunk": Theme({
        "info": "cyan",
        "warning": "bold yellow",
        "error": "bold red",
        "success": "bold bright_green", # neon_green might not exist, use green
        "table.header": "bold magenta",
        "table.border": "cyan",
        "panel.border": "magenta",
        "category": "bold yellow",
        "id": "bold cyan",
        "date": "blue",
    }),
    "macos": Theme({
        "info": "white",
        "warning": "yellow",
        "error": "red",
        "success": "green",
        "table.header": "bold white on blue",
        "table.border": "blue",
        "panel.border": "blue",
        "category": "bold blue",
        "id": "white",
        "date": "dim blue",
    })
}

def get_theme(theme_name: str) -> Theme:
    return THEMES.get(theme_name, THEMES['minimal'])
