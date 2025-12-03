# tests/test_database.py
import os
import tempfile
from utils.database import init_db, create_user, get_user_by_email, create_book, create_summary, get_summaries_by_user, get_conn
from dotenv import load_dotenv

def test_create_and_fetch_user(tmp_path, monkeypatch):
    # Use a temporary DB file for tests
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("SQLITE_PATH", str(db_file))
    init_db()
    uid = create_user("T", "t@example.com", "pass123")
    u = get_user_by_email("t@example.com")
    assert u is not None
    assert u["email"] == "t@example.com"

def test_create_book_and_summary(tmp_path, monkeypatch):
    db_file = tmp_path / "test2.db"
    monkeypatch.setenv("SQLITE_PATH", str(db_file))
    init_db()
    uid = create_user("X", "x@example.com", "pass321")
    bid = create_book(uid, "B Title")
    sid = create_summary(bid, uid, "Short summary", summary_length="short")
    sums = get_summaries_by_user(uid)
    assert len(sums) == 1
    assert sums[0]["summary_text"] == "Short summary"
