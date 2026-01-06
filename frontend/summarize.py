import streamlit as st
from utils.database import get_books_by_user, create_summary
from backend.summarizer import generate_summary
from frontend.auth import require_login

def summarize_page():
    require_login()
    user_id = st.session_state.get("user_id")
    st.markdown("<h1 style='color:#0D47A1;'>📝 Summarize Book</h1>", unsafe_allow_html=True)

    books = get_books_by_user(user_id)
    completed_books = [b for b in books if b["status"] == "completed"]
    if not completed_books:
        st.info("No completed books available. Upload & process a book first.")
        return

    book_titles = {b["title"]: b for b in completed_books}
    selected_title = st.selectbox("📘 Select Book", list(book_titles.keys()))
    selected_book = book_titles[selected_title]

    st.subheader("⚙️ Summary Options")
    length = st.selectbox("Summary Length", ["short", "medium", "long"], index=1)
    style = st.selectbox("Summary Style", ["paragraphs", "bullets"])

    if st.button("🚀 Generate Summary"):
        with st.spinner("Generating summary..."):
            text = selected_book["raw_text"]
            if not text:
                st.error("This book has no extracted text.")
                return
            summary_text = generate_summary(text=text, length=length, style=style)
            st.subheader("📄 Generated Summary")
            st.markdown(f"<div class='glass-summary'>{summary_text}</div>", unsafe_allow_html=True)
            create_summary(book_id=selected_book["book_id"], user_id=user_id,
                           summary_text=summary_text, summary_length=length, summary_style=style,
                           chunk_summaries="", processing_time=0)
            st.success("✅ Summary saved successfully")
