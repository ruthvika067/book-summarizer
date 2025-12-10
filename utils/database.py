import os
import sqlite3
from datetime import datetime
from utils.validation import check_password, hash_password

# =====================================================
# DATABASE PATH & CONNECTION
# =====================================================

def get_db_path():
    """
    Returns SQLite DB path.
    Uses environment variable SQLITE_PATH if set.
    """
    return os.getenv("SQLITE_PATH", "data/app.db")


def get_conn():
    """
    Returns a SQLite connection with Row factory.
    Ensures data folder exists.
    """
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================================
# INITIALIZE DATABASE
# =====================================================

def init_db():
    """
    Create all required tables & indexes.
    Safe to run multiple times.
    """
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
            created_at TEXT NOT NULL,
            processing_time REAL,
            FOREIGN KEY (book_id) REFERENCES books(book_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
    """)

    # Indexes for performance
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
    """
    Create new user (password is hashed).
    Returns user_id.
    """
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

    user_id = cur.lastrowid
    conn.commit()
    conn.close()

    return user_id


def get_user_by_email(email):
    """Fetch user by email."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cur.fetchone()

    conn.close()
    return user


def verify_user_credentials(email, password):
    """
    Validate login credentials.
    Returns user dictionary without password_hash.
    """
    user = get_user_by_email(email)
    if not user:
        return None

    if check_password(password, user["password_hash"]):
        user_dict = dict(user)
        user_dict.pop("password_hash", None)
        return user_dict

    return None


# =====================================================
# BOOK OPERATIONS
# =====================================================

def create_book(user_id, title, author="", chapter="", file_path="", raw_text="", status="uploaded"):
    """
    Insert new book record.
    Returns book_id.
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO books
        (user_id, title, author, chapter, file_path, raw_text, uploaded_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            title,
            author,
            chapter,
            file_path,
            raw_text,
            datetime.now().isoformat(),
            status
        )
    )

    book_id = cur.lastrowid
    conn.commit()
    conn.close()

    return book_id


def update_book_status(book_id, status):
    """Update book status."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("UPDATE books SET status = ? WHERE book_id = ?", (status, book_id))

    conn.commit()
    conn.close()


def update_book_raw_text(book_id, raw_text, status="completed"):
    """
    Update extracted text & status after processing.
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "UPDATE books SET raw_text = ?, status = ? WHERE book_id = ?",
        (raw_text, status, book_id)
    )

    conn.commit()
    conn.close()


def get_books_by_user(user_id):
    """Fetch all books of a user."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT * FROM books WHERE user_id = ? ORDER BY uploaded_at DESC", (user_id,))

    books = cur.fetchall()
    conn.close()
    return books


def get_book_by_id(book_id):
    """Fetch single book."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT * FROM books WHERE book_id = ?", (book_id,))
    book = cur.fetchone()
    conn.close()
    return book


# =====================================================
# SUMMARY OPERATIONS
# =====================================================

def create_summary(book_id, user_id, summary_text, summary_length="", summary_style="", chunk_summaries="", processing_time=None):
    """
    Store generated summary.
    Returns summary_id.
    """
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO summaries
        (book_id, user_id, summary_text, summary_length, summary_style, chunk_summaries, created_at, processing_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            book_id,
            user_id,
            summary_text,
            summary_length,
            summary_style,
            chunk_summaries,
            datetime.now().isoformat(),
            processing_time
        )
    )

    summary_id = cur.lastrowid
    conn.commit()
    conn.close()

    return summary_id


def get_summaries_by_user(user_id):
    """Fetch all summaries of a user."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT * FROM summaries WHERE user_id = ? ORDER BY created_at DESC", (user_id,))

    summaries = cur.fetchall()
    conn.close()
    return summaries


def get_summaries_by_book(book_id):
    """Fetch all summaries for a book."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT * FROM summaries WHERE book_id = ? ORDER BY created_at DESC", (book_id,))

    summaries = cur.fetchall()
    conn.close()
    return summaries
