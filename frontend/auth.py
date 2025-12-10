import streamlit as st
from utils.database import create_user, get_user_by_email, verify_user_credentials

# -------------------------------
# SESSION CHECK
# -------------------------------
def require_login():
    if not st.session_state.get("logged_in", False):
        st.warning("Please log in first.")
        st.stop()

# -------------------------------
# REGISTRATION PAGE
# -------------------------------
def registration_page():
    st.title("📚 Create Your Account")
    st.write("Register to start uploading and summarizing books.")

    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button("Register")
        if submitted:
            # Validation
            if len(name.strip()) < 2 or not all(c.isalpha() or c.isspace() for c in name):
                st.error("❌ Full Name must be at least 2 characters and contain only letters.")
                return
            if "@" not in email or "." not in email:
                st.error("❌ Invalid email format.")
                return
            if len(password) < 8:
                st.error("❌ Password must be at least 8 characters.")
                return
            if password != confirm_password:
                st.error("❌ Passwords do not match.")
                return
            if get_user_by_email(email):
                st.error("❌ Email already registered. Please login.")
                return

            try:
                create_user(name.strip(), email.strip(), password)
                st.success("✅ Account created successfully!")
                st.info("Login to continue.")
            except Exception as e:
                st.error(f"❌ Registration failed: {str(e)}")

# -------------------------------
# LOGIN PAGE
# -------------------------------
def login_page():
    st.title("🔐 Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            try:
                user = verify_user_credentials(email.strip(), password)
                if user:
                    st.session_state["logged_in"] = True
                    st.session_state["user_id"] = user["user_id"]
                    st.session_state["user_name"] = user["name"]
                    st.session_state["user_email"] = user["email"]
                    st.session_state["user_role"] = user["role"]
                    st.success(f"Welcome {user['name']} 🎉")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password")
            except Exception as e:
                st.error(f"❌ Login failed: {str(e)}")

# -------------------------------
# LOGOUT
# -------------------------------
def logout_user():
    for key in ["logged_in", "user_id", "user_name", "user_email", "user_role"]:
        st.session_state.pop(key, None)
    st.success("Logged out successfully ✅")
    st.rerun()
