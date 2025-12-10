import os
import io
from pathlib import Path
from datetime import datetime
from typing import Tuple, Optional

import pdfplumber
from docx import Document

# -----------------------------
# Configuration
# -----------------------------
ALLOWED_EXT = {".txt", ".pdf", ".docx"}
MAX_BYTES = 10 * 1024 * 1024  # 10 MB


# -----------------------------
# File Storage Helpers
# -----------------------------
def ensure_user_upload_folder(base_dir: str, user_id: int) -> str:
    """Ensure upload folder exists for the user and return path."""
    path = Path(base_dir) / "uploads" / str(user_id)
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def save_uploaded_file(uploaded_file, dest_folder: str) -> str:
    """
    Save a Streamlit UploadedFile to dest_folder. Returns saved file path.
    """
    filename = uploaded_file.name
    dest_path = Path(dest_folder) / filename
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(dest_path)


# -----------------------------
# File Validation
# -----------------------------
def validate_file(uploaded_file) -> Tuple[bool, Optional[str]]:
    """
    Validate size and extension. Returns (ok, error_message_or_None).
    """
    if uploaded_file is None:
        return False, "No file uploaded."

    # size check
    try:
        uploaded_file.seek(0, io.SEEK_END)
        size = uploaded_file.tell()
        uploaded_file.seek(0)
    except Exception:
        # fallback: use len(getbuffer())
        try:
            size = len(uploaded_file.getbuffer())
        except Exception:
            size = 0

    if size == 0:
        return False, "Empty file."

    if size > MAX_BYTES:
        return False, f"File too large. Max allowed is {MAX_BYTES // (1024*1024)} MB."

    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_EXT:
        return False, f"Unsupported file type: {ext}. Allowed: {', '.join(ALLOWED_EXT)}."

    return True, None


# -----------------------------
# Text Cleaning Helper
# -----------------------------
def clean_text(text: str) -> str:
    """
    Normalize line breaks, remove extra spaces, preserve paragraphs.
    """
    # Replace multiple line breaks with single
    lines = [line.strip() for line in text.splitlines()]
    cleaned = "\n".join([line for line in lines if line])
    return cleaned


# -----------------------------
# Extraction Functions
# -----------------------------
def extract_text_from_txt(path: str, max_preview_chars: int = 500) -> Tuple[str, str]:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
        txt = clean_text(txt)
        preview = txt[:max_preview_chars]
        return txt, preview
    except Exception:
        return "", ""


def extract_text_from_pdf(path: str, max_preview_chars: int = 500) -> Tuple[str, str]:
    full_text = []
    preview = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                text = clean_text(text)
                full_text.append(text)
                if len("".join(full_text)) < max_preview_chars:
                    preview = "".join(full_text)[:max_preview_chars]
        all_text = "\n".join(full_text)
        return all_text, preview
    except Exception:
        return "", ""


def extract_text_from_docx(path: str, max_preview_chars: int = 500) -> Tuple[str, str]:
    try:
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs]
        all_text = "\n".join(paragraphs)
        all_text = clean_text(all_text)
        preview = all_text[:max_preview_chars]
        return all_text, preview
    except Exception:
        return "", ""


# -----------------------------
# Unified Extraction Function
# -----------------------------
def extract_text(path: str, max_preview_chars: int = 500) -> Tuple[str, str]:
    """
    Detect file type and extract text accordingly.
    Returns (full_text, preview_text)
    """
    ext = Path(path).suffix.lower()
    if ext == ".txt":
        return extract_text_from_txt(path, max_preview_chars)
    elif ext == ".pdf":
        return extract_text_from_pdf(path, max_preview_chars)
    elif ext == ".docx":
        return extract_text_from_docx(path, max_preview_chars)
    else:
        return "", ""
