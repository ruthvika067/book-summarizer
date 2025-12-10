# backend/summarizer.py

from transformers import pipeline

# Global variable to cache the model
summarizer = None

def load_summarizer():
    """
    Load the summarization model if not already loaded.
    Uses a smaller model to reduce memory usage.
    """
    global summarizer
    if summarizer is None:
        summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6", device=-1)  # CPU
    return summarizer

def generate_summary(text: str, length="medium", style="paragraphs") -> str:
    """
    Generate a summary of the given text.
    :param text: full book text
    :param length: "short", "medium", "long"
    :param style: "paragraphs" or "bullets"
    :return: summary string
    """
    if not text:
        return "No text available for summarization."

    # Adjust max tokens based on length
    length_map = {
        "short": 150,
        "medium": 300,
        "long": 500
    }
    max_tokens = length_map.get(length, 300)

    # Load model lazily
    model = load_summarizer()

    # Generate summary
    summary_list = model(text, max_length=max_tokens, min_length=30, do_sample=False)
    summary = summary_list[0]['summary_text']

    # Convert to bullets if requested
    if style == "bullets":
        summary = "\n".join([f"- {s.strip()}" for s in summary.split(". ") if s])

    return summary
