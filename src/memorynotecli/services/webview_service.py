import json
import tempfile
import webbrowser
import os
from pathlib import Path
from typing import List, Optional
from memorynotecli.db import get_notes
from memorynotecli.config import load_config

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "web_view_template.html"

def generate_web_view(limit: int = 2000, category: Optional[str] = None):
    # Fetch notes
    rows = get_notes(category=category, limit=limit)
    
    from memorynotecli.db import get_tags
    
    # Convert to list of dicts
    notes_data = []
    for row in rows:
        tags = get_tags(row['id'])
        notes_data.append({
            "id": row['id'],
            "content_plain": row['content_plain'],
            "created_at": row['created_at'],
            "is_encrypted": bool(row['is_encrypted']),
            "category": row['category'],
            "name_raw": row['name_raw'],
            "pinned": bool(row['pinned']),
            "tags": tags
        })
        
    json_data = json.dumps(notes_data)
    
    # Read template
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Template not found at {TEMPLATE_PATH}")
        
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        html_content = f.read()
        
    # Inject data
    # We look for {{NOTES_JSON}}
    final_html = html_content.replace("{{NOTES_JSON}}", json_data)
    
    # Write to temp file
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as tf:
        temp_path = tf.name
        tf.write(final_html)
        
    return temp_path

def open_web_view(limit: int = 2000, category: Optional[str] = None):
    try:
        path = generate_web_view(limit, category)
        webbrowser.open(f"file://{path}")
        return path
    except Exception as e:
        raise e
