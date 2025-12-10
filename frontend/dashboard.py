import streamlit as st
from utils.database import get_books_by_user, get_summaries_by_user
from frontend.upload import upload_page
from frontend.summarize import summarize_page
from frontend.auth import logout_user, require_login

def dashboard_page():
    """Main dashboard page, requires login"""
    require_login()

    user_id = st.session_state.get("user_id")
    user_name = st.session_state.get("user_name")
    user_role = st.session_state.get("user_role", "user")

    # Initialize recent activities in session if not exists
    if "recent_activities" not in st.session_state:
        st.session_state["recent_activities"] = []

    st.title(f"🏠 Welcome, {user_name}!")
    st.caption(f"Role: {user_role.capitalize()}")

    # Sidebar Navigation
    st.sidebar.title("Navigation")
    page_options = ["Dashboard", "Upload Book", "Summarize Book", "My Books", "My Summaries", "Logout"]
    if user_role == "admin":
        page_options.insert(-1, "Manage Users")

    current_page = st.sidebar.radio("Go to", page_options)

    # -----------------------------
    # Quick Stats
    # -----------------------------
    books = get_books_by_user(user_id)
    summaries = get_summaries_by_user(user_id)

    total_books = len(books)
    total_summaries = len(summaries)
    last_upload = books[-1]["uploaded_at"] if books else "N/A"
    last_summary = summaries[-1]["created_at"] if summaries else "N/A"

    if current_page == "Dashboard":
        st.subheader("📊 Quick Stats")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Books Uploaded", total_books)
        col2.metric("Summaries Generated", total_summaries)
        col3.metric("Last Upload", last_upload)
        col4.metric("Last Summary", last_summary)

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
            st.experimental_rerun()
        if col2.button("View All Summaries"):
            st.session_state["current_page"] = "Summarize Book"
            st.experimental_rerun()

    # -----------------------------
    # Page Navigation
    # -----------------------------
    elif current_page == "Upload Book":
        upload_page()
    elif current_page == "Summarize Book":
        summarize_page()
    elif current_page == "My Books":
        st.subheader("📚 Your Books")
        if not books:
            st.info("No books uploaded yet.")
        else:
            for b in books:
                st.write(f"• {b['title']} ({b['status']})")
    elif current_page == "My Summaries":
        st.subheader("📝 Your Summaries")
        if not summaries:
            st.info("No summaries generated yet.")
        else:
            for s in summaries:
                st.write(f"• {s['summary_text'][:100]}... (Book ID: {s['book_id']})")
    elif current_page == "Manage Users" and user_role == "admin":
        st.subheader("👥 User Management (Admin)")
        st.info("Admin features can be implemented here.")
    elif current_page == "Logout":
        logout_user()
