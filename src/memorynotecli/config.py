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
    home = Path.home()
    config_dir = home / CONFIG_DIR_NAME
    return config_dir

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
