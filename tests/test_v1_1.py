import pytest
import os
import sqlite3
import json
from pathlib import Path
from memorynotecli.db import init_db, get_connection, add_note, get_notes, pin_note, unpin_note, add_tag, remove_tag, get_tags
from memorynotecli.cli import app
from typer.testing import CliRunner

runner = CliRunner()

@pytest.fixture
def mock_db(tmp_path, monkeypatch):
    """
    Sets up a temporary DB for testing v1.1 features.
    """
    d = tmp_path / ".memorynote"
    d.mkdir()
    db_path = d / "memorynote.db"
    
    # Mock config dir (for get_config_dir used in cli, encryption, etc)
    monkeypatch.setattr("memorynotecli.config.get_config_dir", lambda: d)
    
    # Mock db path. db.py imports get_db_path from config. 
    # To be safe, patch both config definition and the copy in db/cli if they did "from x import y"
    # Assuming standard import structure:
    monkeypatch.setattr("memorynotecli.config.get_db_path", lambda: db_path)
    
    # If modules already loaded, we might need to patch where they are used if they used "from ... import"
    # Checking db.py imports: "from memorynotecli.config import ..., get_db_path"
    try:
        monkeypatch.setattr("memorynotecli.db.get_db_path", lambda: db_path)
    except AttributeError:
        pass # Maybe not imported directly or name differs
        
    try:
        monkeypatch.setattr("memorynotecli.cli.get_db_path", lambda: db_path)
    except AttributeError:
        pass
    
    # Init DB
    init_db()
    return db_path

def test_pin_flow(mock_db):
    # Create category first
    from memorynotecli.db import get_or_create_category
    cat_id = get_or_create_category("test", "test")
    
    # Add note
    note_id = add_note(cat_id, "Text", None, False, "test")
    
    # Pin
    assert pin_note(note_id) is True
    
    # Verify
    notes = get_notes(pinned_only=True)
    assert len(notes) == 1
    assert notes[0]['id'] == note_id
    assert notes[0]['pinned'] == 1
    
    # Unpin
    assert unpin_note(note_id) is True
    
    # Verify
    notes = get_notes(pinned_only=True)
    assert len(notes) == 0

def test_tags_flow(mock_db):
    from memorynotecli.db import get_or_create_category
    cat_id = get_or_create_category("test", "test")
    
    note_id = add_note(cat_id, "Tagged Note", None, False, "test")
    
    # Add tag
    add_tag(note_id, "urgent")
    add_tag(note_id, "Work") # Should normalize to 'work'
    
    tags = get_tags(note_id)
    assert "urgent" in tags
    assert "work" in tags
    assert len(tags) == 2
    
    # Remove tag
    assert remove_tag(note_id, "urgent") is True
    tags = get_tags(note_id)
    assert len(tags) == 1
    assert "work" in tags
    
def test_export_import(mock_db):
    from memorynotecli.db import get_or_create_category
    cat_id = get_or_create_category("test", "test")
    
    # Setup data
    id1 = add_note(cat_id, "Note 1", None, False, "test")
    add_tag(id1, "t1")
    pin_note(id1)
    
    id2 = add_note(cat_id, "Note 2", None, False, "test")
    
    # Export
    result = runner.invoke(app, ["export", "--output", "test_export.json"])
    assert result.exit_code == 0
    assert os.path.exists("test_export.json")
    
    # Verify JSON content
    with open("test_export.json", "r") as f:
        data = json.load(f)
        assert len(data['notes']) == 2
        n1 = next(n for n in data['notes'] if n['content'] == "Note 1")
        assert n1['pinned'] is True
        assert "t1" in n1['tags']
        
    # Import
    # First clear DB to test merge (though effectively new IDs)
    # We will import into SAME DB, so we expect duplication (new IDs)
    result = runner.invoke(app, ["import", "test_export.json", "--merge"])
    assert result.exit_code == 0
    
    notes = get_notes(limit=100)
    assert len(notes) == 4 # 2 original + 2 imported
    
    # Clean up
    if os.path.exists("test_export.json"):
        os.remove("test_export.json")
