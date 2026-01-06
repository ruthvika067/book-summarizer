import streamlit as st
from utils.database import get_books_by_user, get_summaries_by_user
from frontend.upload import upload_page
from frontend.summarize import summarize_page
from frontend.auth import logout_user, require_login
from frontend.export_ui import export_summary_ui
from streamlit.runtime.scriptrunner import RerunException, get_script_run_ctx

def dashboard_page():
    require_login()
    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")
    user_role = st.session_state.get("user_role", "user")

    if "recent_activities" not in st.session_state:
        st.session_state["recent_activities"] = []

    # Welcome Header
    st.markdown(f"<h1 style='color:#0D47A1;'>🏠 Welcome, {user_name}!</h1>", unsafe_allow_html=True)
    st.caption(f"Role: {user_role.capitalize()}")

    # Sidebar Navigation
    page_options = ["Dashboard", "Upload Book", "Summarize Book", "My Books", "My Summaries", "Logout"]
    if user_role == "admin":
        page_options.insert(-2, "Manage Users")
    current_page = st.sidebar.radio("Go to", page_options)

    # Fetch data
    books = get_books_by_user(user_id)
    summaries = get_summaries_by_user(user_id)

    # ---------------- Dashboard ----------------
    if current_page == "Dashboard":
        total_books = len(books)
        total_summaries = len(summaries)
        last_upload = books[-1]["uploaded_at"] if books else "N/A"
        last_summary = summaries[-1]["created_at"] if summaries else "N/A"

        st.subheader("📊 Quick Stats")
        col1, col2, col3, col4 = st.columns(4)
        col1.markdown(f"<div class='quick-card'>Books Uploaded<br><b>{total_books}</b></div>", unsafe_allow_html=True)
        col2.markdown(f"<div class='quick-card'>Summaries Generated<br><b>{total_summaries}</b></div>", unsafe_allow_html=True)
        col3.markdown(f"<div class='quick-card'>Last Upload<br><b>{last_upload}</b></div>", unsafe_allow_html=True)
        col4.markdown(f"<div class='quick-card'>Last Summary<br><b>{last_summary}</b></div>", unsafe_allow_html=True)

        st.divider()
        st.subheader("📝 Recent Activity")
        activities = st.session_state.get("recent_activities", [])
        if not activities:
            st.info("No recent activity yet.")
        else:
            for act in activities[-10:]:
                st.write(f"- {act}")

        st.divider()
        st.subheader("⚡ Quick Actions")
        col1, col2 = st.columns(2)
        if col1.button("Upload New Book"):
            st.session_state["current_page"] = "Upload Book"
            raise RerunException(get_script_run_ctx())
        if col2.button("View All Summaries"):
            st.session_state["current_page"] = "My Summaries"
            raise RerunException(get_script_run_ctx())

    # ---------------- Upload ----------------
    elif current_page == "Upload Book":
        upload_page()

    # ---------------- Summarize ----------------
    elif current_page == "Summarize Book":
        summarize_page()

    # ---------------- My Books ----------------
    elif current_page == "My Books":
        st.subheader("📚 Your Books")
        if not books:
            st.info("No books uploaded yet.")
        else:
            for b in books:
                st.markdown(f"### {b['title']}")
                st.write(f"Author: {b['author'] if 'author' in b.keys() else 'Unknown'}")
                st.write(f"Uploaded At: {b['uploaded_at'] if 'uploaded_at' in b.keys() else 'N/A'}")
                st.write("---")

    # ---------------- My Summaries ----------------
    elif current_page == "My Summaries":
        st.subheader("🧾 Your Summaries")
        if not summaries:
            st.info("No summaries generated yet.")
        else:
            for s in summaries:
                # Find corresponding book
                book = next((b for b in books if b['book_id'] == s['book_id']), None)
                st.markdown(f"### {book['title'] if book else 'Unknown Book'}")
                
                # Display summary text safely with unique key
                st.text_area(
                    "Summary",
                    value=s["summary_text"],
                    height=200,
                    disabled=True,
                    key=f"summary_text_area_{s['summary_id']}_{s['book_id']}"
                )

                # Export buttons (TXT / PDF)
                if book:
                    export_summary_ui(summary=s, book=book)
                st.divider()

    # ---------------- Admin ----------------
    elif current_page == "Manage Users" and user_role == "admin":
        st.subheader("👥 User Management (Admin)")
        st.info("Admin features can be implemented here.")

    # ---------------- Logout ----------------
    elif current_page == "Logout":
        logout_user()
