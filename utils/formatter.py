from datetime import datetime

def format_summary_content(
    title,
    author,
    summary_text,
    model_used,
    include_original=False,
    original_text=None
):
    date_str = datetime.now().strftime("%d %B %Y")

    content = f"""
Title: {title}
Author: {author}
Generated On: {date_str}
Model Used: {model_used}

----------------------------------------

SUMMARY:

{summary_text}
"""

    if include_original and original_text:
        content += f"""

----------------------------------------

ORIGINAL TEXT (Excerpt):

{original_text}
"""

    return content.strip()
