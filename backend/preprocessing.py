import re
import nltk
from langdetect import detect, LangDetectException

# -----------------------------
# NOTE: Run once to download punkt tokenizer for sentence splitting
# nltk.download('punkt')
# -----------------------------

# -----------------------------
# 1. Clean extracted text
# -----------------------------
def clean_text(text, remove_special_chars=False):
    """
    Remove extra spaces, normalize line breaks, clean text.
    Optionally remove special characters (preserve punctuation if needed)
    """
    if not text:
        return ""

    # Normalize line breaks
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    # Remove tabs and multiple spaces
    text = re.sub(r'\s+', ' ', text)

    # Remove extra blank lines
    text = re.sub(r'\n\s*\n', '\n\n', text)

    # Optional: remove special characters but keep punctuation
    if remove_special_chars:
        text = re.sub(r'[^A-Za-z0-9.,;:!?\'\"\s]', '', text)

    return text.strip()


# -----------------------------
# 2. Sentence segmentation
# -----------------------------
def segment_sentences(text):
    """
    Split text into sentences using NLTK tokenizer
    Handles edge cases like abbreviations (Dr., Mr., etc.) and decimals
    """
    if not text:
        return []

    sentences = nltk.sent_tokenize(text)

    # Additional handling for common abbreviations can be added here
    return sentences


# -----------------------------
# 3. Language detection
# -----------------------------
def detect_language(text):
    """
    Detect language of the text using langdetect
    Returns language code (e.g., 'en')
    """
    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        return "unknown"


# -----------------------------
# 4. Text statistics
# -----------------------------
def calculate_text_stats(text):
    """
    Calculate word count, char count, sentence count,
    average sentence length, estimated reading time
    """
    words = text.split()
    sentences = segment_sentences(text)

    word_count = len(words)
    char_count = len(text)
    sentence_count = len(sentences)
    avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
    reading_time_min = word_count / 200  # average reading speed: 200 wpm

    return {
        "word_count": word_count,
        "char_count": char_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(avg_sentence_length, 2),
        "estimated_reading_time_min": round(reading_time_min, 2)
    }


# -----------------------------
# 5. Chunk long text
# -----------------------------
def chunk_text(text, chunk_size=1000, overlap=100):
    """
    Split text into chunks without breaking sentences
    chunk_size and overlap are in words
    """
    sentences = segment_sentences(text)
    chunks = []
    current_chunk = []
    current_length = 0
    chunk_id = 1

    for sentence in sentences:
        sentence_length = len(sentence.split())
        if current_length + sentence_length > chunk_size:
            # Save current chunk
            chunks.append({
                "chunk_id": chunk_id,
                "text": " ".join(current_chunk)
            })

            # Handle overlap
            overlap_sentences = current_chunk[-overlap:] if overlap < len(current_chunk) else current_chunk
            current_chunk = overlap_sentences.copy()
            current_length = sum(len(s.split()) for s in current_chunk)
            chunk_id += 1

        current_chunk.append(sentence)
        current_length += sentence_length

    if current_chunk:
        chunks.append({
            "chunk_id": chunk_id,
            "text": " ".join(current_chunk)
        })

    return chunks


# -----------------------------
# 6. Optional stop word removal
# -----------------------------
def remove_stop_words(text, stopwords=None):
    """
    Remove stop words from text
    """
    if not stopwords:
        # Default English stop words
        stopwords = set(nltk.corpus.stopwords.words('english'))
    words = text.split()
    filtered_words = [w for w in words if w.lower() not in stopwords]
    return " ".join(filtered_words)


# -----------------------------
# 7. Full preprocessing pipeline
# -----------------------------
def preprocess_for_summarization(text, chunk_size=1000, remove_special_chars=False):
    """
    Complete preprocessing pipeline for summarization
    """
    if not text or len(text.split()) < 100:
        raise ValueError("Text too short for summarization (minimum 100 words required)")

    if len(text.split()) > 100_000:
        raise ValueError("Text too long for summarization (max 100,000 words supported)")

    # Step 1: Clean text
    cleaned_text = clean_text(text, remove_special_chars=remove_special_chars)

    # Step 2: Detect language
    language = detect_language(cleaned_text)

    # Step 3: Segment sentences
    sentences = segment_sentences(cleaned_text)

    # Step 4: Calculate statistics
    stats = calculate_text_stats(cleaned_text)

    # Step 5: Chunk text
    chunks = chunk_text(cleaned_text, chunk_size=chunk_size)

    return {
        "cleaned_text": cleaned_text,
        "language": language,
        "sentences": sentences,
        "stats": stats,
        "chunks": chunks
    }



 
 # -----------------------------
# 8. Example usage: print all outputs
# -----------------------------



"""
if __name__ == "__main__":
    # Step 1: Specify the path to the text file
    file_path = "11.txt"

    # Step 2: Read the text content from the file
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # Step 3: Run the preprocessing pipeline
    output = preprocess_for_summarization(text, chunk_size=1000)

    # Step 4: Print all outputs to visualize results
    # Cleaned Text
    print("✅ Cleaned Text:\n", output["cleaned_text"], "\n")

    # Language Detection
    print("✅ Language Detected:\n", output["language"], "\n")

    # Sentence Segmentation
    print("✅ Sentences:\n", output["sentences"], "\n")

    # Text Statistics (words, chars, sentence count, avg sentence length, reading time)
    print("✅ Text Statistics:\n", output["stats"], "\n")

    # Chunked Text (for long documents)
    print("✅ Chunks:\n", output["chunks"], "\n")
"""
# Note: The above code block is commented out to prevent execution.
# You can remove the triple quotes to run it in your local environment.
