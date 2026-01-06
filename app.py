import streamlit as st
from utils.database import init_db

# Auth
from frontend.auth import login_page, registration_page, logout_user

# User pages
from frontend.dashboard import dashboard_page
from frontend.upload import upload_page
from frontend.summarize import summarize_page
from frontend.my_summaries import my_summaries_page

# Admin pages
from frontend.admin_dashboard import admin_dashboard

from streamlit.runtime.scriptrunner import RerunException


# -------------------------
# SESSION STATE INIT
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "user_name" not in st.session_state:
    st.session_state["user_name"] = ""

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None

if "role" not in st.session_state:
    st.session_state["role"] = "user"   # default role


# -------------------------
# MAIN APP
# -------------------------
def main():
    # Initialize DB once
    init_db()

    # Sidebar header
    st.sidebar.markdown(
        "<h2 style='color:#0D47A1;'>📘 Summiz Platform</h2>",
        unsafe_allow_html=True
    )

    try:
        # -------------------------
        # LOGGED IN FLOW
        # -------------------------
        if st.session_state.get("logged_in"):
            st.sidebar.success(f"Logged in as {st.session_state['user_name']}")

            # Role-based navigation
            if st.session_state.get("role") == "admin":
                page = st.sidebar.radio(
                    "Go to",
                    [
                        "Dashboard",
                        "Upload Book",
                        "Summarize Book",
                        "Admin Dashboard",
                        "Logout"
                    ]
                )
            else:
                page = st.sidebar.radio(
                    "Go to",
                    [
                        "Dashboard",
                        "Upload Book",
                        "Summarize Book",
                        "My Summaries",
                        "Logout"
                    ]
                )

            # -------------------------
            # PAGE ROUTING
            # -------------------------
            if page == "Dashboard":
                dashboard_page()

            elif page == "Upload Book":
                upload_page()

            elif page == "Summarize Book":
                summarize_page()

            elif page == "My Summaries":
                my_summaries_page()

            elif page == "Admin Dashboard":
                admin_dashboard()

            elif page == "Logout":
                logout_user()

        # -------------------------
        # NOT LOGGED IN FLOW
        # -------------------------
        else:
            page = st.sidebar.radio("Authentication", ["Login", "Register"])

            if page == "Login":
                login_page()
            else:
                registration_page()

    except RerunException:
        # Streamlit internal rerun safety
        pass


if __name__ == "__main__":
    main()
