import os
import pytest
from memorynotecli.db import init_db, get_connection, get_or_create_category, add_note
from memorynotecli.config import get_config_dir

@pytest.fixture
def test_db(monkeypatch, tmp_path):
    # Mock config dir to use a temp path
    def mock_get_config_dir():
        return tmp_path
    
    monkeypatch.setattr("memorynotecli.config.get_config_dir", mock_get_config_dir)
    monkeypatch.setattr("memorynotecli.db.get_db_path", lambda: tmp_path / "memorynote.db")
    
    init_db()
    return tmp_path / "memorynote.db"

def test_category_creation(test_db):
    cat_id = get_or_create_category("work", "Work")
    assert cat_id is not None
    
    conn = get_connection()
    row = conn.execute("SELECT * FROM categories WHERE id=?", (cat_id,)).fetchone()
    assert row['name_norm'] == "work"
    assert row['name_raw'] == "Work"
    conn.close()

def test_add_note(test_db):
    cat_id = get_or_create_category("ideas", "Ideas")
    note_id = add_note(cat_id, "Some cool idea", None, False, "manual")
    
    assert note_id is not None
    conn = get_connection()
    row = conn.execute("SELECT * FROM notes WHERE id=?", (note_id,)).fetchone()
    assert row['content_plain'] == "Some cool idea"
    assert row['category_id'] == cat_id
    conn.close()
