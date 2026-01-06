import sqlite3
from utils.database import get_db_path

conn = sqlite3.connect(get_db_path())
cur = conn.cursor()

# Add version_number column if it doesn't exist
try:
    cur.execute("ALTER TABLE summaries ADD COLUMN version_number INTEGER DEFAULT 1")
    print("✅ version_number column added successfully")
except sqlite3.OperationalError as e:
    if "duplicate column" in str(e):
        print("ℹ version_number column already exists")
    else:
        raise

conn.commit()
conn.close()
