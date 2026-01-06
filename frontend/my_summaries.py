import streamlit as st
from utils.database import get_summaries_by_user, delete_summary, create_summary, get_book_by_id
from streamlit.runtime.scriptrunner import RerunException, get_script_run_ctx

def my_summaries_page():
    st.subheader("📝 Your Summaries")
    user_id = st.session_state.get("user_id")

    if not user_id:
        st.warning("You must be logged in to view your summaries.")
        return

    summaries = get_summaries_by_user(user_id)

    if not summaries:
        st.info("No summaries generated yet.")
        return

    # Display summaries
    for row in summaries:
        s = dict(row)  # Convert sqlite3.Row to dict
        summary_id = s.get('summary_id')
        book_id = s.get('book_id')
        title = s.get('title', 'N/A')
        version = s.get('version_number', 1)
        summary_text = s.get('summary_text', '')
        length = s.get('summary_length', 'N/A')
        style = s.get('summary_style', 'N/A')
        created = s.get('created_at', 'N/A')

        # Display summary card
        st.markdown(
            f"<div class='glass-summary' style='padding:10px; border-radius:10px; background:rgba(255,255,255,0.1); margin-bottom:10px;'>"
            f"<b>Title:</b> {title} | <b>Version:</b> {version} | <b>Length:</b> {length} | <b>Style:</b> {style} | <b>Created:</b> {created}<br>"
            f"{summary_text[:200]}...<br>"
            f"<b>Book ID:</b> {book_id}</div>",
            unsafe_allow_html=True
        )

        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button(f"Edit {summary_id}", key=f"edit_{summary_id}"):
                st.session_state['edit_summary_id'] = summary_id
                st.session_state['edit_text'] = summary_text
                st.session_state['edit_title'] = title
                st.session_state['edit_version'] = version
                st.session_state['edit_length'] = length
                st.session_state['edit_style'] = style
                raise RerunException(get_script_run_ctx())
        with col2:
            if st.button(f"Delete {summary_id}", key=f"delete_{summary_id}"):
                delete_summary(summary_id, user_id)
                st.success(f"Deleted summary {summary_id}")
                raise RerunException(get_script_run_ctx())

    # Edit form
    if 'edit_summary_id' in st.session_state:
        st.subheader("✏️ Edit Summary")
        edit_id = st.session_state['edit_summary_id']
        edit_text = st.text_area("Summary Text", st.session_state['edit_text'])
        edit_title = st.text_input("Title", st.session_state['edit_title'])
        edit_version = st.number_input("Version", value=st.session_state['edit_version'], step=1)
        edit_length = st.text_input("Length", st.session_state['edit_length'])
        edit_style = st.text_input("Style", st.session_state['edit_style'])

        if st.button("Update Summary"):
            # Delete old summary and recreate to maintain versioning
            delete_summary(edit_id, user_id)

            # Use the same book_id from the previous summary
            book_id = s.get('book_id', 1)

            create_summary(
                book_id=book_id,
                user_id=user_id,
                summary_text=edit_text,
                summary_length=edit_length,
                summary_style=edit_style
            )
            st.success("Summary updated successfully!")

            # Clear edit session
            for key in ['edit_summary_id', 'edit_text', 'edit_title', 'edit_version', 'edit_length', 'edit_style']:
                del st.session_state[key]
            raise RerunException(get_script_run_ctx())
