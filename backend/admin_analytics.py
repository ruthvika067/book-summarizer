import sqlite3
from utils.database import get_db_path

DB_PATH = get_db_path()

def total_summaries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM summaries")
    count = cur.fetchone()[0]
    conn.close()
    return count


def average_summary_length():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT AVG(LENGTH(summary_text)) FROM summaries")
    avg = cur.fetchone()[0]
    conn.close()
    return int(avg) if avg else 0


def most_active_users():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT u.name, COUNT(s.summary_id) as total
        FROM summaries s
        JOIN users u ON s.user_id = u.user_id
        GROUP BY s.user_id
        ORDER BY total DESC
        LIMIT 5
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
