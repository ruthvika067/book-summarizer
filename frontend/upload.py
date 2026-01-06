import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from pathlib import Path
from datetime import datetime
from utils.file_utils import validate_file, ensure_user_upload_folder, save_uploaded_file, extract_text
from utils.database import create_book, update_book_status, update_book_raw_text, get_books_by_user
from backend.session_utils import require_login

BASE_DATA_DIR = "data"

def upload_page():
    require_login()
    st.markdown("<h1 style='color:#0D47A1;'>📤 Upload Book</h1>", unsafe_allow_html=True)
    st.caption("Supported: TXT, PDF, DOCX • Max 10MB")

    user_id = st.session_state.get("user_id")
    user_folder = ensure_user_upload_folder(BASE_DATA_DIR, user_id)

    with st.form("upload_form"):
        uploaded_file = st.file_uploader("Choose a book file", type=["txt","pdf","docx"])
        title = st.text_input("Book Title (optional)")
        author = st.text_input("Author (optional)")
        chapter = st.text_input("Chapter / Section (optional)")
        submit = st.form_submit_button("Upload & Process")

    if submit:
        if not uploaded_file:
            st.error("Please select a file to upload.")
            return
        ok, error = validate_file(uploaded_file)
        if not ok:
            st.error(error)
            return
        saved_path = save_uploaded_file(uploaded_file, user_folder)
        filename = Path(saved_path).name
        filesize_kb = Path(saved_path).stat().st_size // 1024
        if not title:
            title = filename
        book_id = create_book(user_id=user_id, title=title, author=author, chapter=chapter,
                              file_path=saved_path, raw_text="", status="processing")
        st.success(f"✅ Uploaded **{filename}** ({filesize_kb} KB)")
        st.info("Starting extraction...")
        with st.spinner("Extracting text..."):
            try:
                raw_text, preview = extract_text(saved_path, max_preview_chars=800)
                update_book_raw_text(book_id, raw_text, status="completed")
                st.success("✅ Text extraction completed")
                st.write("**Statistics**")
                st.write(f"• Words: {len(raw_text.split())}")
                st.write(f"• Characters: {len(raw_text)}")
                if preview:
                    st.markdown(f"<div class='quick-card'>{preview}</div>", unsafe_allow_html=True)
                recent_activities = st.session_state.get("recent_activities", [])
                recent_activities.insert(0, f"Uploaded '{title}' - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                st.session_state["recent_activities"] = recent_activities[:10]
            except Exception as e:
                update_book_status(book_id, "failed")
                st.error(f"❌ Processing failed: {e}")

    st.divider()
    st.subheader("📚 Upload History")
    books = get_books_by_user(user_id)
    if not books:
        st.info("No uploads yet.")
    else:
        for b in books:
            st.markdown(f"<div class='quick-card'>{b['title']} ({b['status']})</div>", unsafe_allow_html=True)
