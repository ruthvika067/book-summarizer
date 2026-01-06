# backend/summarizer.py

import re

# Try importing transformers safely
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except Exception:
    TRANSFORMERS_AVAILABLE = False

# -----------------------------
# MODEL CACHE
# -----------------------------
_summarizer = None


def load_summarizer():
    """
    Try loading HuggingFace summarizer.
    If it fails (disk/RAM), return None.
    """
    global _summarizer

    if not TRANSFORMERS_AVAILABLE:
        return None

    if _summarizer is None:
        try:
            _summarizer = pipeline(
                "summarization",
                model="sshleifer/distilbart-cnn-12-6",
                device=-1  # CPU only
            )
        except Exception:
            _summarizer = None

    return _summarizer


# -----------------------------
# CHUNKING (Task 10)
# -----------------------------
def _chunk_text(text, max_words=800):
    """
    Split large text into word chunks.
    """
    words = text.split()
    for i in range(0, len(words), max_words):
        yield " ".join(words[i:i + max_words])


# -----------------------------
# FALLBACK SUMMARIZER (NO ML)
# -----------------------------
def _lightweight_summary(text, length="medium", style="paragraphs"):
    """
    NO-ML fallback summarizer (guaranteed to work)
    """
    sentences = re.split(r'(?<=[.!?]) +', text)

    length_map = {
        "short": 5,
        "medium": 10,
        "long": 15
    }

    selected = sentences[:length_map.get(length, 10)]

    if style == "bullets":
        return "\n".join(f"- {s.strip()}" for s in selected if s.strip())
    else:
        return " ".join(selected)


# ==================================================
# TASK 12: POST-PROCESSING FUNCTIONS
# ==================================================

def _split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 3]


def _remove_duplicates(sentences):
    seen = set()
    unique = []

    for s in sentences:
        key = re.sub(r'\W+', '', s.lower())
        if key not in seen:
            seen.add(key)
            unique.append(s)

    return unique


def _reorder_sentences(sentences):
    # Longer, more informative sentences first
    return sorted(sentences, key=lambda s: -len(s))


def _enforce_length(sentences, max_words):
    final = []
    count = 0

    for s in sentences:
        words = s.split()
        if count + len(words) <= max_words:
            final.append(s)
            count += len(words)
        else:
            break

    return final


def _format_summary(sentences, style="paragraphs"):
    if style == "bullets":
        return "\n".join(f"- {s}" for s in sentences)
    else:
        paragraphs = []
        for i in range(0, len(sentences), 3):
            paragraphs.append(" ".join(sentences[i:i + 3]))
        return "\n\n".join(paragraphs)


# -----------------------------
# MAIN SUMMARY FUNCTION
# -----------------------------
def generate_summary(text: str, length="medium", style="paragraphs") -> str:
    """
    Generate summary using HuggingFace if possible,
    otherwise fallback to lightweight summarizer.
    Includes Task 12 post-processing.
    """

    if not text or not text.strip():
        return "No text available for summarization."

    summarizer = load_summarizer()

    # -----------------------------
    # FALLBACK MODE
    # -----------------------------
    if summarizer is None:
        raw_summary = _lightweight_summary(text, length, style)
    else:
        # HuggingFace token control
        length_map = {
            "short": 120,
            "medium": 250,
            "long": 400
        }
        max_tokens = length_map.get(length, 250)

        summaries = []

        try:
            for chunk in _chunk_text(text):
                result = summarizer(
                    chunk,
                    max_length=max_tokens,
                    min_length=50,
                    do_sample=False
                )
                summaries.append(result[0]["summary_text"])

            raw_summary = " ".join(summaries)

        except Exception:
            raw_summary = _lightweight_summary(text, length, style)

    # ==================================================
    # TASK 12: POST-PROCESSING PIPELINE
    # ==================================================
    sentences = _split_sentences(raw_summary)
    sentences = _remove_duplicates(sentences)
    sentences = _reorder_sentences(sentences)

    word_limit = {
        "short": 150,
        "medium": 300,
        "long": 500
    }.get(length, 300)

    sentences = _enforce_length(sentences, word_limit)
    final_summary = _format_summary(sentences, style)

    return final_summary.strip()
