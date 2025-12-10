# utils/validation.py
import re
from datetime import datetime
import hashlib
import base64

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")


# -------------------------
# EMAIL VALIDATION
# -------------------------
def is_valid_email(email: str) -> bool:
    return EMAIL_REGEX.match(email) is not None


# -------------------------
# PASSWORD HASHING (SHA-256 + BASE64)
# -------------------------
def hash_password(password: str) -> str:
    """
    Hash password with SHA-256 and encode using Base64.
    Output: string safe for storing in SQLite TEXT column.
    """
    sha_hash = hashlib.sha256(password.encode("utf-8")).digest()
    base64_hash = base64.b64encode(sha_hash).decode("utf-8")
    return base64_hash


def check_password(password: str, stored_hash: str) -> bool:
    """
    Compare password with stored Base64-encoded hash.
    """
    sha_hash = hashlib.sha256(password.encode("utf-8")).digest()
    base64_hash = base64.b64encode(sha_hash).decode("utf-8")
    return base64_hash == stored_hash


# -------------------------
# TIME UTILITY
# -------------------------
def now_utc():
    """Return current UTC datetime (naive)"""
    return datetime.utcnow()
