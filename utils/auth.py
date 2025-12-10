# utils/auth.py
import re
import bcrypt
from typing import Tuple, Optional
from datetime import datetime

# Password policy:
# minimum 8 chars, at least 1 uppercase, 1 lowercase, 1 digit, 1 special char
PASSWORD_REGEX = re.compile(
    r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$'
)

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
NAME_REGEX = re.compile(r'^[A-Za-z ]{2,}$')  # letters and spaces, min 2 chars

def validate_name(name: str) -> Tuple[bool, Optional[str]]:
    if not name or not name.strip():
        return False, "Name cannot be empty."
    if not NAME_REGEX.match(name.strip()):
        return False, "Name should contain only letters and spaces and be at least 2 characters."
    return True, None

def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    if not email or not email.strip():
        return False, "Email cannot be empty."
    if not EMAIL_REGEX.match(email.strip()):
        return False, "Invalid email format."
    return True, None

def validate_password(password: str) -> Tuple[bool, Optional[str]]:
    if not password:
        return False, "Password cannot be empty."
    if not PASSWORD_REGEX.match(password):
        return False, (
            "Password must be at least 8 characters long and include "
            "uppercase, lowercase, number, and special character."
        )
    return True, None

def hash_password(password: str) -> str:
    """Return bcrypt hashed password (utf-8 string)."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(password: str, hashed: str) -> bool:
    """Verify password against stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

def make_user_payload(name: str, email: str, password_hash: str, role: str = 'user') -> dict:
    return {
        "name": name.strip(),
        "email": email.strip().lower(),
        "password_hash": password_hash,
        "created_at": datetime.utcnow(),
        "role": role
    }
