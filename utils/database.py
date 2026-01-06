import os
import sqlite3
import json
from datetime import datetime
from utils.validation import check_password, hash_password

# =====================================================
# DATABASE PATH & CONNECTION
# =====================================================

def get_db_path():
    return os.getenv("SQLITE_PATH", "data/app.db")


def get_conn():
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================================
# INITIALIZE DATABASE
# =====================================================

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            author TEXT,
            chapter TEXT,
            file_path TEXT NOT NULL,
            raw_text TEXT,
            uploaded_at TEXT NOT NULL,
            status TEXT DEFAULT 'uploaded',

            -- ✅ TASK 10 PROGRESS TRACKING
            progress_message TEXT,
            progress_percentage INTEGER DEFAULT 0,

            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS summaries (
            summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            summary_text TEXT NOT NULL,
            summary_length TEXT,
            summary_style TEXT,
            chunk_summaries TEXT,
            version_number INTEGER DEFAULT 1,
            created_at TEXT NOT NULL,
            processing_time REAL,
            FOREIGN KEY (book_id) REFERENCES books(book_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_books_user_id ON books(user_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_summaries_user_id ON summaries(user_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_summaries_book_id ON summaries(book_id);")

    conn.commit()
    conn.close()


# =====================================================
# USER OPERATIONS
# =====================================================

def create_user(name, email, password, role="user"):
    password_hash = hash_password(password)

    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO users (name, email, password_hash, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, email, password_hash, role, datetime.now().isoformat())
    )

    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def get_user_by_email(email):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cur.fetchone()
    conn.close()
    return user


def verify_user_credentials(email, password):
    user = get_user_by_email(email)
    if not user:
        return None

    if check_password(password, user["password_hash"]):
        u = dict(user)
        u.pop("password_hash", None)
        return u
    return None


# =====================================================
# BOOK OPERATIONS
# =====================================================

def create_book(user_id, title, author="", chapter="", file_path="", raw_text="", status="uploaded"):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO books
        (user_id, title, author, chapter, file_path, raw_text, uploaded_at, status, progress_message, progress_percentage)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            title,
            author,
            chapter,
            file_path,
            raw_text,
            datetime.now().isoformat(),
            status,
            "Uploaded",
            0
        )
    )

    conn.commit()
    book_id = cur.lastrowid
    conn.close()
    return book_id


def update_book_status(book_id, status):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE books SET status = ? WHERE book_id = ?",
        (status, book_id)
    )
    conn.commit()
    conn.close()


def update_book_raw_text(book_id, raw_text, status="completed"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE books SET raw_text = ?, status = ? WHERE book_id = ?",
        (raw_text, status, book_id)
    )
    conn.commit()
    conn.close()


def update_progress(book_id, message, percentage):
    """
    ✅ TASK 10: Progress tracking for frontend polling
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE books
        SET progress_message = ?, progress_percentage = ?
        WHERE book_id = ?
        """,
        (message, percentage, book_id)
    )
    conn.commit()
    conn.close()


def get_books_by_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM books WHERE user_id = ? ORDER BY uploaded_at DESC",
        (user_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def get_book_by_id(book_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
    book = cur.fetchone()
    conn.close()
    return book


# =====================================================
# SUMMARY OPERATIONS (with VERSIONING)
# =====================================================

def create_summary(
    book_id,
    user_id,
    summary_text,
    summary_length="",
    summary_style="",
    chunk_summaries=None,
    processing_time=None
):
    """
    Store generated summary with versioning.
    """
    if chunk_summaries is None:
        chunk_summaries = ""
    elif isinstance(chunk_summaries, (list, dict)):
        chunk_summaries = json.dumps(chunk_summaries)

    conn = get_conn()
    cur = conn.cursor()

    # Calculate version number
    cur.execute(
        "SELECT COUNT(*) FROM summaries WHERE book_id = ?",
        (book_id,)
    )
    version = cur.fetchone()[0] + 1

    cur.execute(
        """
        INSERT INTO summaries
        (book_id, user_id, summary_text, summary_length, summary_style,
         chunk_summaries, version_number, created_at, processing_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            book_id,
            user_id,
            summary_text,
            summary_length,
            summary_style,
            chunk_summaries,
            version,
            datetime.now().isoformat(),
            processing_time
        )
    )

    conn.commit()
    summary_id = cur.lastrowid
    conn.close()
    return summary_id


def get_summaries_by_user(user_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT s.summary_id, s.book_id, b.title, s.summary_text, s.version_number,
               s.summary_length, s.summary_style, s.created_at
        FROM summaries s
        JOIN books b ON s.book_id = b.book_id
        WHERE s.user_id = ?
        ORDER BY s.created_at DESC
        """,
        (user_id,)
    )

    rows = cur.fetchall()
    conn.close()
    return rows


def get_summaries_by_book(book_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT summary_id, version_number, summary_length, created_at
        FROM summaries
        WHERE book_id = ?
        ORDER BY version_number DESC
        """,
        (book_id,)
    )

    rows = cur.fetchall()
    conn.close()
    return rows


def delete_summary(summary_id, user_id):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        DELETE FROM summaries
        WHERE summary_id = ? AND user_id = ?
        """,
        (summary_id, user_id)
    )

    conn.commit()
    conn.close()
