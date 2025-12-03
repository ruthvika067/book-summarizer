# utils/validation.py
import re
from datetime import datetime
import bcrypt

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")

def is_valid_email(email: str) -> bool:
    return EMAIL_REGEX.match(email) is not None

def hash_password(password: str) -> bytes:
    """Return bcrypt hashed bytes"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

def check_password(password: str, hashed: bytes) -> bool:
    """Check plaintext password against bcrypt hash"""
    if isinstance(hashed, str):
        hashed = hashed.encode("utf-8")
    return bcrypt.checkpw(password.encode("utf-8"), hashed)

def now_utc():
    """Return current UTC datetime (naive)"""
    return datetime.utcnow()
