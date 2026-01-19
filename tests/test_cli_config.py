import pytest
from typer.testing import CliRunner
from memorynotecli.cli import app
from memorynotecli.config import load_config, save_config, DEFAULT_CONFIG

runner = CliRunner()

@pytest.fixture(autouse=True)
def clean_config(tmp_path):
    # Mock config path implies we should mock the config functions 
    # OR we let it run but it might touch user config if we don't mock paths.
    # PROPER WAY: Mock `memorynotecli.config.get_config_dir`
    
    import memorynotecli.config
    original_func = memorynotecli.config.get_config_dir
    
    def mock_get_config_dir():
        d = tmp_path / ".memorynote"
        d.mkdir(exist_ok=True)
        return d
        
    memorynotecli.config.get_config_dir = mock_get_config_dir
    yield
    memorynotecli.config.get_config_dir = original_func

def test_config_defaults():
    result = runner.invoke(app, ["config", "get"])
    assert result.exit_code == 0
    assert "theme = minimal" in result.stdout

def test_config_set_get():
    result = runner.invoke(app, ["config", "set", "theme", "cyberpunk"])
    assert result.exit_code == 0
    assert "Set theme = cyberpunk" in result.stdout
    
    result = runner.invoke(app, ["config", "get", "theme"])
    assert result.exit_code == 0
    assert "theme = cyberpunk" in result.stdout

def test_config_set_invalid_theme():
    result = runner.invoke(app, ["config", "set", "theme", "badtheme"])
    assert result.exit_code == 0
    assert "Invalid theme" in result.stdout

def test_theme_shortcut():
    result = runner.invoke(app, ["theme", "macos"])
    assert result.exit_code == 0
    assert "Theme set to macos" in result.stdout
    
    result = runner.invoke(app, ["config", "get", "theme"])
    assert "theme = macos" in result.stdout
