import streamlit as st
from utils.database import get_books_by_user, get_summaries_by_user, create_summary, update_book_status
from backend.summarizer import generate_summary
from frontend.auth import require_login

def summarize_page():
    """Page to generate and view summaries"""
    require_login()

    user_id = st.session_state.get("user_id")

    st.title("📝 Summarize Your Book")

    books = get_books_by_user(user_id)
    if not books:
        st.info("No books uploaded yet. Upload a book first.")
        return

    # Select book to summarize
    book_titles = [b["title"] for b in books if b["status"] == "completed"]
    book_map = {b["title"]: b for b in books if b["status"] == "completed"}

    if not book_titles:
        st.info("No books ready for summarization yet.")
        return

    selected_title = st.selectbox("Select a Book", book_titles)
    selected_book = book_map[selected_title]

    # Summary options
    length = st.selectbox("Summary Length", ["short", "medium", "long"], index=1)
    style = st.selectbox("Summary Style", ["paragraphs", "bullets"], index=0)

    if st.button("Generate Summary"):
        st.info("Generating summary... This may take a few seconds.")
        text = selected_book["raw_text"]

        summary_text = generate_summary(text, length=length, style=style)
        st.subheader("📄 Summary")
        st.text(summary_text)

        # Save summary in DB
        create_summary(
            book_id=selected_book["book_id"],
            user_id=user_id,
            summary_text=summary_text,
            summary_length=length,
            summary_style=style,
            chunk_summaries=[],
            processing_time=0
        )

        # Update recent activity
        if "recent_activities" not in st.session_state:
            st.session_state["recent_activities"] = []
        st.session_state["recent_activities"].append(f"Generated summary for '{selected_title}'")
