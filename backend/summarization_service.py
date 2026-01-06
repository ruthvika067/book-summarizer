# backend/summarization_service.py

import time
from models.summarizer import Summarizer
from backend.preprocessing import preprocess_for_summarization


def generate_summary(text: str, summary_length="medium"):
    start_time = time.time()

    # Preprocess text (Task 8)
    processed = preprocess_for_summarization(text)
    chunks = processed["chunks"]

    summarizer = Summarizer()

    chunk_summaries = []
    for idx, chunk in enumerate(chunks):
        summary = summarizer.summarize_chunk(
            chunk["text"],
            length_option=summary_length
        )
        chunk_summaries.append(summary)

    final_summary = summarizer.combine_chunk_summaries(
        chunk_summaries,
        length_option=summary_length
    )

    processing_time = round(time.time() - start_time, 2)

    return {
        "summary_text": final_summary,
        "chunk_summaries": chunk_summaries,
        "processing_time": processing_time,
        "stats": processed["stats"]
    }
