import streamlit as st
from backend.admin_analytics import (
    total_summaries,
    average_summary_length,
    most_active_users
)
from frontend.auth import require_login

def admin_dashboard():
    require_login()

    if st.session_state.get("role") != "admin":
        st.error("Admin access only")
        return

    st.title("🛠 Admin Dashboard")

    st.metric("Total Summaries", total_summaries())
    st.metric("Average Summary Length", average_summary_length())

    st.subheader("🔥 Most Active Users")
    for user, count in most_active_users():
        st.write(f"{user} — {count} summaries")
