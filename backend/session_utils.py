# backend/session_utils.py
import streamlit as st

def set_session_user(user):
    st.session_state['logged_in'] = True
    st.session_state['user_id'] = user.get('_id') or user.get('user_id')
    st.session_state['user_name'] = user.get('name')
    st.session_state['user_email'] = user.get('email')
    st.session_state['user_role'] = user.get('role', 'user')

def is_logged_in():
    return st.session_state.get('logged_in', False)

def require_login():
    # call in pages that require authentication
    if not is_logged_in():
        st.error("You must be logged in to access this page.")
        st.stop()
