# frontend/export_ui.py

import streamlit as st
from fpdf import FPDF

def export_summary_ui(summary, book):
    """
    UI for exporting a summary in TXT or PDF format.

    Parameters:
        summary: sqlite3.Row object containing summary info
        book: sqlite3.Row object containing book info
    """

    st.subheader("📤 Export Summary")

    # ---------------- UNIQUE CHECKBOX ----------------
    include_original = st.checkbox(
        "Include original text",
        key=f"include_original_{book['book_id']}_{summary['summary_id']}"
    )

    # ------------- COLUMNS FOR BUTTONS -------------
    col1, col2 = st.columns(2)

    # ---------------- TXT DOWNLOAD ----------------
    if col1.button(
        "⬇ Download as TXT",
        key=f"txt_{book['book_id']}_{summary['summary_id']}"
    ):
        txt_content = f"Title: {book['title']}\n"
        txt_content += f"Author: {book['author'] if 'author' in book.keys() else 'Unknown'}\n"
        txt_content += f"Generated On: {summary['created_at'] if 'created_at' in summary.keys() else 'N/A'}\n"
        txt_content += f"Model Used: {summary['model_used'] if 'model_used' in summary.keys() else 'N/A'}\n"
        txt_content += "\n" + "-"*40 + "\n\n"
        txt_content += "SUMMARY:\n\n" + summary["summary_text"] + "\n"
        txt_content += "\n" + "-"*40 + "\n\n"

        if include_original and "original_text" in book.keys():
            txt_content += "ORIGINAL TEXT:\n\n" + book["original_text"] + "\n"

        st.download_button(
            label="Download TXT",
            data=txt_content,
            file_name=f"{book['title']}_summary.txt",
            mime="text/plain",
            key=f"download_txt_{book['book_id']}_{summary['summary_id']}"
        )

    # ---------------- PDF DOWNLOAD ----------------
    if col2.button(
        "📄 Download as PDF",
        key=f"pdf_{book['book_id']}_{summary['summary_id']}"
    ):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, f"{book['title']}", ln=True)
        pdf.set_font("Arial", "", 12)
        pdf.ln(5)

        pdf.multi_cell(
            0, 8,
            f"Author: {book['author'] if 'author' in book.keys() else 'Unknown'}"
        )
        pdf.multi_cell(
            0, 8,
            f"Generated On: {summary['created_at'] if 'created_at' in summary.keys() else 'N/A'}"
        )
        pdf.multi_cell(
            0, 8,
            f"Model Used: {summary['model_used'] if 'model_used' in summary.keys() else 'N/A'}"
        )
        pdf.ln(5)
        pdf.multi_cell(0, 8, "SUMMARY:\n\n" + summary["summary_text"])
        pdf.ln(5)

        if include_original and "original_text" in book.keys():
            pdf.multi_cell(0, 8, "ORIGINAL TEXT:\n\n" + book["original_text"])

        # Convert PDF to bytes for Streamlit
        pdf_bytes = pdf.output(dest='S').encode('latin1')

        st.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name=f"{book['title']}_summary.pdf",
            mime="application/pdf",
            key=f"download_pdf_{book['book_id']}_{summary['summary_id']}"
        )
