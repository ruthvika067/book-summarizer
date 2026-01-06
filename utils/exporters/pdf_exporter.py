from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from io import BytesIO
from utils.formatter import format_summary_content

def generate_pdf_file(
    title,
    author,
    summary_text,
    model_used,
    include_original=False,
    original_text=None
):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    formatted_text = format_summary_content(
        title=title,
        author=author,
        summary_text=summary_text,
        model_used=model_used,
        include_original=include_original,
        original_text=original_text
    )

    for line in formatted_text.split("\n\n"):
        elements.append(Paragraph(line.replace("\n", "<br/>"), styles["Normal"]))
        elements.append(Spacer(1, 12))

    doc.build(elements)
    buffer.seek(0)
    return buffer
