import streamlit as st
from utils.database import create_user, get_user_by_email, verify_user_credentials

def require_login():
    if not st.session_state.get("logged_in", False):
        st.warning("Please log in first.")
        st.stop()

def registration_page():
    st.markdown("<h1 style='color:#0D47A1;'>📚 Summiz - Create Account</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#1B1B1B;'>Register to start uploading and summarizing books with AI.</p>", unsafe_allow_html=True)
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Register")
        if submitted:
            if len(name.strip()) < 2 or not all(c.isalpha() or c.isspace() for c in name):
                st.error("❌ Name must be at least 2 letters only.")
                return
            if "@" not in email or "." not in email:
                st.error("❌ Invalid email.")
                return
            if len(password) < 8:
                st.error("❌ Password too short.")
                return
            if password != confirm_password:
                st.error("❌ Passwords do not match.")
                return
            if get_user_by_email(email):
                st.error("❌ Email already registered.")
                return
            try:
                create_user(name.strip(), email.strip(), password)
                st.success("✅ Account created!")
                st.info("Login to continue.")
            except Exception as e:
                st.error(f"❌ Failed: {str(e)}")

def login_page():
    st.markdown("<h1 style='color:#0D47A1;'>🔐 Login to Summiz</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#1B1B1B;'>Enter your credentials to access your books and summaries.</p>", unsafe_allow_html=True)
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

def logout_user():
    for key in ["logged_in","user_id","user_name","user_email","user_role"]:
        st.session_state.pop(key, None)
    st.success("Logged out successfully ✅")
    st.rerun()
