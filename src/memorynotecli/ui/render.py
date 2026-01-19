from rich.console import Console
from memorynotecli.config import load_config
from memorynotecli.ui.themes import get_theme

def get_console() -> Console:
    config = load_config()
    theme_name = config.get("theme", "minimal")
    theme = get_theme(theme_name)
    return Console(theme=theme)

# We can add helper functions here to render specific components if needed,
# but for now just getting the console with the right theme is sufficient.
