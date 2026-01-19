import sqlite3
from typing import Optional, List, Tuple
from datetime import datetime
from memorynotecli.config import get_db_path

def get_connection():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Categories table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name_norm TEXT UNIQUE NOT NULL,
        name_raw TEXT,
        created_at TEXT
    )
    """)
    
    # Notes table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER,
        content_plain TEXT NULL,
        content_cipher BLOB NULL,
        is_encrypted INTEGER NOT NULL DEFAULT 0,
        created_at TEXT,
        source TEXT,
        meta_json TEXT NULL,
        pinned INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(category_id) REFERENCES categories(id)
    )
    """)
    
    # Migrations Checks
    # Check if 'pinned' column exists (v1.1 migration)
    cursor.execute("PRAGMA table_info(notes)")
    columns = [r['name'] for r in cursor.fetchall()]
    if 'pinned' not in columns:
        cursor.execute("ALTER TABLE notes ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0")
        conn.commit()
    
    # Tags table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    """)
    
    # Note Tags table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS note_tags (
        note_id INTEGER,
        tag_id INTEGER,
        PRIMARY KEY (note_id, tag_id),
        FOREIGN KEY(note_id) REFERENCES notes(id) ON DELETE CASCADE,
        FOREIGN KEY(tag_id) REFERENCES tags(id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

def get_or_create_category(name_norm: str, name_raw: str) -> int:
    """Returns category_id, creating it if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM categories WHERE name_norm = ?", (name_norm,))
    row = cursor.fetchone()
    
    if row:
        category_id = row['id']
        # Optionally update name_raw to the most recent usage casing
        cursor.execute("UPDATE categories SET name_raw = ? WHERE id = ?", (name_raw, category_id))
        conn.commit()
    else:
        created_at = datetime.now().isoformat()
        cursor.execute("INSERT INTO categories (name_norm, name_raw, created_at) VALUES (?, ?, ?)", 
                       (name_norm, name_raw, created_at))
        conn.commit()
        category_id = cursor.lastrowid
        
    conn.close()
    return category_id

def add_note(category_id: int, content_plain: Optional[str], content_cipher: Optional[bytes], 
             is_encrypted: bool, source: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    
    created_at = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO notes 
        (category_id, content_plain, content_cipher, is_encrypted, created_at, source, pinned)
        VALUES (?, ?, ?, ?, ?, ?, 0)
    """, (category_id, content_plain, content_cipher, int(is_encrypted), created_at, source))
    
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return note_id

def get_notes(category: Optional[str] = None, limit: int = 50, offset: int = 0, pinned_only: bool = False) -> List[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT n.id, n.content_plain, n.created_at, n.is_encrypted, n.pinned, c.name_norm as category, c.name_raw
        FROM notes n
        JOIN categories c ON n.category_id = c.id
    """
    params = []
    
    conditions = []
    if category:
        conditions.append("c.name_norm = ?")
        params.append(category)
        
    if pinned_only:
        conditions.append("n.pinned = 1")
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    # Order by pinned first, then date
    query += " ORDER BY n.pinned DESC, n.created_at DESC LIMIT ? OFFSET ?"
    params.append(limit)
    params.append(offset)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_note(note_id: int) -> Optional[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT n.*, c.name_norm as category, c.name_raw
        FROM notes n
        JOIN categories c ON n.category_id = c.id
        WHERE n.id = ?
    """
    cursor.execute(query, (note_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def add_tag(note_id: int, tag_raw: str) -> None:
    # Normalize tag
    from memorynotecli.normalize import normalize_category
    tag_clean = normalize_category(tag_raw)
    if not tag_clean: return
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get/Create tag
    cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_clean,))
    conn.commit()
    cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_clean,))
    tag_id = cursor.fetchone()['id']
    
    # Link
    cursor.execute("INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)", (note_id, tag_id))
    conn.commit()
    conn.close()

def remove_tag(note_id: int, tag_raw: str) -> bool:
    from memorynotecli.normalize import normalize_category
    tag_clean = normalize_category(tag_raw)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_clean,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False
        
    tag_id = row['id']
    cursor.execute("DELETE FROM note_tags WHERE note_id = ? AND tag_id = ?", (note_id, tag_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

def get_tags(note_id: int) -> List[str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.name FROM tags t
        JOIN note_tags nt ON t.id = nt.tag_id
        WHERE nt.note_id = ?
    """, (note_id,))
    rows = cursor.fetchall()
    conn.close()
    return [r['name'] for r in rows]

def search_notes(query_str: str, category: Optional[str] = None, tag: Optional[str] = None) -> List[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()
    
    # Simple LIKE search for now. FTS (Full Text Search) could be used later if needed.
    # If tag is present, we need join
    joins = """
        JOIN categories c ON n.category_id = c.id
    """
    
    conditions = ["n.content_plain LIKE ?"]
    params = [f"%{query_str}%"]
    
    if category:
        conditions.append("c.name_norm = ?")
        params.append(category)
        
    if tag:
        # Check if tag exists first to fail fast? No, just empty result.
        # We need distinct notes
        joins += " JOIN note_tags nt ON n.id = nt.note_id JOIN tags t ON nt.tag_id = t.id"
        conditions.append("t.name = ?")
        params.append(tag)
        
    sql = f"""
        SELECT DISTINCT n.id, n.content_plain, n.created_at, n.is_encrypted, n.pinned, c.name_norm as category, c.name_raw
        FROM notes n
        {joins}
        WHERE {" AND ".join(conditions)}
        ORDER BY n.pinned DESC, n.created_at DESC LIMIT 50
    """
    
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_note(note_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

def clear_category(category: str) -> int:
    conn = get_connection()
    # first get cat id
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE name_norm = ?", (category,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return 0
        
    cat_id = row['id']
    cursor.execute("DELETE FROM notes WHERE category_id = ?", (cat_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected

def pin_note(note_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE notes SET pinned = 1 WHERE id = ?", (note_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

def unpin_note(note_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE notes SET pinned = 0 WHERE id = ?", (note_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0
