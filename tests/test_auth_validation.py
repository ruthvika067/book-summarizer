# tests/test_auth_validation.py
from utils.auth import validate_name, validate_email, validate_password

def test_name():
    ok, err = validate_name("Ruthvika")
    assert ok

def test_name_invalid():
    ok, err = validate_name("R")
    assert not ok

def test_email_valid():
    ok, err = validate_email("test@example.com")
    assert ok

def test_email_invalid():
    ok, err = validate_email("bad-email")
    assert not ok

def test_password_valid():
    ok, err = validate_password("Aa1!abcd")
    assert ok

def test_password_invalid():
    ok, err = validate_password("short")
    assert not ok
