import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

APP_NAME = "memorynotecli"
CONFIG_DIR_NAME = ".memorynote"

DEFAULT_CONFIG = {
    "theme": "minimal",
    "max_note_bytes": 16384,
    "encryption_enabled": False,
    "encryption_recipient": "",
    "web_export_limit": 2000,
    "editor_override": None,
}

def get_config_dir() -> Path:
    """Returns the path to the configuration directory."""
    override = os.environ.get("MEMORYNOTE_HOME")
    if override:
        return Path(override).expanduser()

    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA")
        return Path(base) / APP_NAME if base else Path.home() / "AppData" / "Roaming" / APP_NAME

    if sys_platform() == "Darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME

    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    return Path(xdg_config) / APP_NAME if xdg_config else Path.home() / CONFIG_DIR_NAME


def sys_platform() -> str:
    import platform

    return platform.system()

def get_config_path() -> Path:
    return get_config_dir() / "config.json"

def get_db_path() -> Path:
    return get_config_dir() / "memorynote.db"

def ensure_config_exists() -> None:
    """Creates the config directory and default config file if they don't exist."""
    config_dir = get_config_dir()
    if not config_dir.exists():
        config_dir.mkdir(parents=True, exist_ok=True)
    
    config_path = get_config_path()
    if not config_path.exists():
        save_config(DEFAULT_CONFIG)

def load_config() -> Dict[str, Any]:
    """Loads the configuration from disk. returns defaults if file missing or corrupt."""
    ensure_config_exists()
    config_path = get_config_path()
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Merge with defaults to ensure all keys exist
            config = DEFAULT_CONFIG.copy()
            config.update(data)
            return config
    except (json.JSONDecodeError, OSError):
        return DEFAULT_CONFIG.copy()

def save_config(config: Dict[str, Any]) -> None:
    """Saves the configuration to disk."""
    config_dir = get_config_dir()
    if not config_dir.exists():
        config_dir.mkdir(parents=True, exist_ok=True)
        
    config_path = get_config_path()
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

def update_config_key(key: str, value: Any) -> None:
    config = load_config()
    config[key] = value
    save_config(config)

def get_config_key(key: str, default: Any = None) -> Any:
    return load_config().get(key, default)
