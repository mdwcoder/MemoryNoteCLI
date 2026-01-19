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
        FOREIGN KEY(category_id) REFERENCES categories(id)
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
        (category_id, content_plain, content_cipher, is_encrypted, created_at, source)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (category_id, content_plain, content_cipher, int(is_encrypted), created_at, source))
    
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return note_id

def get_notes(category: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT n.id, n.content_plain, n.created_at, n.is_encrypted, c.name_norm as category, c.name_raw
        FROM notes n
        JOIN categories c ON n.category_id = c.id
    """
    params = []
    
    if category:
        query += " WHERE c.name_norm = ?"
        params.append(category)
        
    query += " ORDER BY n.created_at DESC LIMIT ? OFFSET ?"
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

def search_notes(query_str: str, category: Optional[str] = None) -> List[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()
    
    # Simple LIKE search for now. FTS (Full Text Search) could be used later if needed.
    sql = """
        SELECT n.id, n.content_plain, n.created_at, n.is_encrypted, c.name_norm as category, c.name_raw
        FROM notes n
        JOIN categories c ON n.category_id = c.id
        WHERE n.content_plain LIKE ?
    """
    params = [f"%{query_str}%"]
    
    if category:
        sql += " AND c.name_norm = ?"
        params.append(category)
        
    sql += " ORDER BY n.created_at DESC LIMIT 50"
    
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
