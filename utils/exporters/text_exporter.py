from utils.formatter import format_summary_content

def generate_txt_file(
    title,
    author,
    summary_text,
    model_used,
    include_original=False,
    original_text=None
):
    content = format_summary_content(
        title=title,
        author=author,
        summary_text=summary_text,
        model_used=model_used,
        include_original=include_original,
        original_text=original_text
    )

    return content.encode("utf-8")
