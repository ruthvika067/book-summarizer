import re
from collections import Counter

# -----------------------------
# Sentence Splitting
# -----------------------------
def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 3]


# -----------------------------
# Remove Duplicate Sentences
# -----------------------------
def remove_duplicates(sentences):
    seen = set()
    unique = []

    for s in sentences:
        key = re.sub(r'\W+', '', s.lower())
        if key not in seen:
            seen.add(key)
            unique.append(s)

    return unique


# -----------------------------
# Reorder Sentences (Simple Logic)
# -----------------------------
def reorder_sentences(sentences):
    # Longer, informative sentences first
    return sorted(sentences, key=lambda s: -len(s))


# -----------------------------
# Enforce Length Constraint
# -----------------------------
def enforce_length(sentences, max_words):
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


# -----------------------------
# Formatting Enhancement
# -----------------------------
def format_summary(sentences, style="paragraphs"):
    if style == "bullets":
        return "\n".join([f"• {s}" for s in sentences])
    else:
        paragraphs = []
        for i in range(0, len(sentences), 3):
            paragraphs.append(" ".join(sentences[i:i+3]))
        return "\n\n".join(paragraphs)


# -----------------------------
# Keyword Extraction (Optional)
# -----------------------------
def extract_keywords(text, top_k=5):
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    common = Counter(words).most_common(top_k)
    return [w for w, _ in common]
