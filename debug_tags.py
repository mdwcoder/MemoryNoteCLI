from memorynotecli.db import get_tags, get_connection
import sqlite3

print("Checking tags for note 4...")
tags = get_tags(4)
print(f"Tags from get_tags(4): {tags}")

conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT * FROM tags")
print("All Tags:", cursor.fetchall())
cursor.execute("SELECT * FROM note_tags")
print("All NoteTags:", cursor.fetchall())
conn.close()
