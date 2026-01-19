from memorynotecli.db import add_note, get_or_create_category, get_notes, get_note, delete_note, search_notes, clear_category
from memorynotecli.config import get_config_dir

# Re-use fixtures from test_db_basic by importing or just simple setup if allowed?
# Better to create a new test file properly using conftest.py pattern or copy fixture.
# I'll just copy the fixture for speed as it's small.

import pytest
from memorynotecli.db import init_db

@pytest.fixture
def test_db(monkeypatch, tmp_path):
    monkeypatch.setattr("memorynotecli.config.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("memorynotecli.db.get_db_path", lambda: tmp_path / "memorynote.db")
    init_db()
    return tmp_path / "memorynote.db"

def test_retrieval(test_db):
    cat = get_or_create_category("work", "WORK")
    add_note(cat, "Note 1", None, False, "manual")
    add_note(cat, "Note 2", None, False, "manual")
    
    notes = get_notes(category="work")
    assert len(notes) == 2
    assert notes[0]['content_plain'] == "Note 2" # Descending order

def test_search(test_db):
    cat = get_or_create_category("misc", "Misc")
    add_note(cat, "Apple pie recipe", None, False, "manual")
    add_note(cat, "Banana split", None, False, "manual")
    
    results = search_notes("Apple")
    assert len(results) == 1
    assert "Apple" in results[0]['content_plain']

def test_delete(test_db):
    cat = get_or_create_category("tmp", "tmp")
    nid = add_note(cat, "Delete me", None, False, "manual")
    assert delete_note(nid) is True
    assert delete_note(nid) is False # Already deleted

def test_clear(test_db):
    cat = get_or_create_category("logs", "Logs")
    add_note(cat, "Log 1", None, False, "manual")
    add_note(cat, "Log 2", None, False, "manual")
    
    count = clear_category("logs")
    assert count == 2
    assert len(get_notes("logs")) == 0
