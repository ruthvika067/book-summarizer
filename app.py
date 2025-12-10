import streamlit as st
from frontend.auth import login_page, registration_page, logout_user
from frontend.dashboard import dashboard_page
from frontend.upload import upload_page

# -------------------------
# SESSION STATE INIT
# -------------------------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# -------------------------
# MAIN APP
# -------------------------
def main():
    st.sidebar.title("📘 Book Summarizer")

    if st.session_state.get("logged_in"):
        st.sidebar.success(f"Logged in as {st.session_state['user_name']}")
        page = st.sidebar.radio(
            "Navigation",
            ["Dashboard", "Upload Book", "Logout"]
        )

        if page == "Dashboard":
            dashboard_page()
        elif page == "Upload Book":
            upload_page()
        elif page == "Logout":
            logout_user()

    else:
        page = st.sidebar.radio(
            "Authentication",
            ["Login", "Register"]
        )
        if page == "Login":
            login_page()
        else:
            registration_page()


if __name__ == "__main__":
    main()
