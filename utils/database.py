# utils/database.py
import os
import sqlite3
from sqlite3 import Connection
from datetime import datetime
import json
from dotenv import load_dotenv
from utils.validation import hash_password, is_valid_email, check_password, now_utc

load_dotenv()

DB_PATH = os.getenv("SQLITE_PATH", "data/book_summaries.db")

def get_conn() -> Connection:
    """Return a sqlite3 connection with foreign keys enabled."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Create tables and indexes if they don't exist."""
    conn = get_conn()
    c = conn.cursor()

    # Users
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash BLOB NOT NULL,
        created_at TIMESTAMP NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','user'))
    );
    """)

    # Books
    c.execute("""
    CREATE TABLE IF NOT EXISTS books (
        book_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        author TEXT,
        chapter TEXT,
        file_path TEXT,
        raw_text TEXT,
        uploaded_at TIMESTAMP,
        status TEXT NOT NULL CHECK(status IN ('uploaded','processing','completed','failed')),
        FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
    );
    """)

    # Summaries
    c.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        summary_text TEXT,
        summary_length TEXT CHECK(summary_length IN ('short','medium','long')),
        summary_style TEXT CHECK(summary_style IN ('paragraphs','bullets')),
        chunk_summaries TEXT, -- JSON string
        created_at TIMESTAMP,
        processing_time REAL,
        FOREIGN KEY(book_id) REFERENCES books(book_id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
    );
    """)

    # Indexes for performance
    c.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);")
    c.execute("CREATE INDEX IF NOT EXISTS idx_books_user ON books(user_id);")
    c.execute("CREATE INDEX IF NOT EXISTS idx_books_status ON books(status);")
    c.execute("CREATE INDEX IF NOT EXISTS idx_summaries_user ON summaries(user_id);")
    c.execute("CREATE INDEX IF NOT EXISTS idx_summaries_book ON summaries(book_id);")

    conn.commit()
    conn.close()

# -------------------------
# USERS
# -------------------------
def create_user(name: str, email: str, password: str, role: str = "user") -> int:
    """
    Insert new user. Returns user_id.
    Raises sqlite3.IntegrityError for duplicate emails.
    Raises ValueError for invalid email/role.
    """
    if not is_valid_email(email):
        raise ValueError("Invalid email format")
    if role not in ("admin", "user"):
        raise ValueError("Role must be 'admin' or 'user'")
    password_hash = hash_password(password)
    created_at = now_utc()

    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (name, email, password_hash, created_at, role) VALUES (?, ?, ?, ?, ?)",
            (name, email, password_hash, created_at, role)
        )
        conn.commit()
        user_id = c.lastrowid
    finally:
        conn.close()
    return user_id

def get_user_by_email(email: str) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id: int) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def verify_user_credentials(email: str, password: str) -> dict | None:
    """Return user dict (without password_hash) if credentials match, else None."""
    user = get_user_by_email(email)
    if not user:
        return None
    stored_hash = user["password_hash"]
    if isinstance(stored_hash, str):
        stored_hash = stored_hash.encode("utf-8")
    if check_password(password, stored_hash):
        user_copy = dict(user)
        user_copy.pop("password_hash", None)
        return user_copy
    return None

# -------------------------
# BOOKS
# -------------------------
def create_book(user_id: int, title: str, author: str = None, chapter: str = None,
                file_path: str = None, raw_text: str = None) -> int:
    """Insert new book record and return book_id."""
    uploaded_at = now_utc()
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO books (user_id, title, author, chapter, file_path, raw_text, uploaded_at, status)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
              (user_id, title, author, chapter, file_path, raw_text, uploaded_at, "uploaded"))
    conn.commit()
    book_id = c.lastrowid
    conn.close()
    return book_id

def get_book_by_id(book_id: int) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def get_books_by_user(user_id: int, limit: int = 50) -> list:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT ?", (user_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_book_status(book_id: int, status: str) -> int:
    """Update book status. Returns number of rows updated (0 or 1)."""
    if status not in ("uploaded", "processing", "completed", "failed"):
        raise ValueError("Invalid status")
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE books SET status = ? WHERE book_id = ?", (status, book_id))
    conn.commit()
    affected = c.rowcount
    conn.close()
    return affected

# -------------------------
# SUMMARIES
# -------------------------
def create_summary(book_id: int, user_id: int, summary_text: str,
                   summary_length: str = "medium", summary_style: str = "paragraphs",
                   chunk_summaries: list | None = None, processing_time: float | None = None) -> int:
    """Insert a summary and return summary_id. chunk_summaries stored as JSON string."""
    if summary_length not in ("short", "medium", "long"):
        raise ValueError("Invalid summary_length")
    if summary_style not in ("paragraphs", "bullets"):
        raise ValueError("Invalid summary_style")
    created_at = now_utc()
    chunk_json = json.dumps(chunk_summaries or [])
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO summaries
                 (book_id, user_id, summary_text, summary_length, summary_style, chunk_summaries, created_at, processing_time)
                 VALUES (?,?,?,?,?,?,?,?)""",
              (book_id, user_id, summary_text, summary_length, summary_style, chunk_json, created_at, processing_time))
    conn.commit()
    summary_id = c.lastrowid
    conn.close()
    return summary_id

def get_summary_by_id(summary_id: int) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM summaries WHERE summary_id = ?", (summary_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    rec = dict(row)
    rec["chunk_summaries"] = json.loads(rec["chunk_summaries"] or "[]")
    return rec

def get_summaries_by_user(user_id: int, limit: int = 50) -> list:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM summaries WHERE user_id = ? ORDER BY created_at DESC LIMIT ?", (user_id, limit))
    rows = c.fetchall()
    conn.close()
    results = []
    for r in rows:
        rec = dict(r)
        rec["chunk_summaries"] = json.loads(rec["chunk_summaries"] or "[]")
        results.append(rec)
    return results
