import time
import asyncio
import logging

from backend.preprocessing import preprocess_for_summarization
from models.summarizer import Summarizer
from utils.database import (
    get_book_by_id,
    update_book_status,
    save_summary,
    update_progress
)

# -------------------------------------------------
# MAIN SUMMARY ORCHESTRATION FUNCTION
# -------------------------------------------------

async def generate_summary(book_id, user_id, summary_options):
    """
    End-to-end summary generation pipeline:
    Fetch → Preprocess → Summarize → Combine → Save
    """

    start_time = time.time()

    try:
        # -------------------------------------------------
        # STEP 1: Fetch book data
        # -------------------------------------------------
        book = get_book_by_id(book_id)

        if not book or not book.get("raw_text"):
            raise ValueError("Book text not found")

        raw_text = book["raw_text"]
        update_book_status(book_id, "processing")

        # -------------------------------------------------
        # STEP 2: Preprocess text (Task 8)
        # -------------------------------------------------
        preprocessed = preprocess_for_summarization(
            raw_text,
            chunk_size=summary_options.get("chunk_size", 1000)
        )

        chunks = preprocessed["chunks"]

        if not chunks:
            raise ValueError("No text chunks generated")

        # -------------------------------------------------
        # STEP 3: Initialize summarization model (Task 9)
        # -------------------------------------------------
        summarizer = Summarizer(
            model_name=summary_options.get(
                "model", "facebook/bart-large-cnn"
            )
        )

        length_params = summarizer.set_summary_length(
            summary_options.get("length", "medium")
        )

        # -------------------------------------------------
        # STEP 4: Chunk-wise summarization with progress
        # -------------------------------------------------
        chunk_summaries = []
        total_chunks = len(chunks)

        for index, chunk in enumerate(chunks):
            update_progress(
                book_id,
                f"Summarizing chunk {index + 1} of {total_chunks}",
                int(((index + 1) / total_chunks) * 100)
            )

            summary_text = ""
            for retry in range(3):  # retry logic
                try:
                    summary_text = summarizer.summarize_chunk(
                        chunk["text"],
                        **length_params
                    )
                    break
                except Exception as e:
                    logging.warning(
                        f"Chunk {index+1} failed attempt {retry+1}: {str(e)}"
                    )

            chunk_summaries.append(summary_text)
            await asyncio.sleep(0)  # non-blocking

        # -------------------------------------------------
        # STEP 5: Combine chunk summaries
        # -------------------------------------------------
        combined_summary = summarizer.combine_chunk_summaries(chunk_summaries)

        # -------------------------------------------------
        # STEP 6: Post-process final summary
        # -------------------------------------------------
        final_summary = summarizer.post_process_summary(combined_summary)

        # -------------------------------------------------
        # STEP 7: Format summary style
        # -------------------------------------------------
        if summary_options.get("style") == "bullets":
            final_summary = convert_to_bullets(final_summary)

        # -------------------------------------------------
        # STEP 8: Save summary to database
        # -------------------------------------------------
        processing_time = round(time.time() - start_time, 2)

        summary_id = save_summary(
            book_id=book_id,
            user_id=user_id,
            summary_text=final_summary,
            chunk_summaries=chunk_summaries,
            options=summary_options,
            processing_time=processing_time
        )

        # -------------------------------------------------
        # STEP 9: Update book status
        # -------------------------------------------------
        update_book_status(book_id, "completed")

        return {
            "success": True,
            "summary_id": summary_id,
            "summary": final_summary,
            "processing_time": processing_time
        }

    except Exception as error:
        update_book_status(book_id, "failed")
        logging.error(f"Summary generation failed: {str(error)}")

        return {
            "success": False,
            "error": str(error)
        }


# -------------------------------------------------
# BULLET POINT FORMATTER
# -------------------------------------------------

def convert_to_bullets(summary_text):
    """
    Convert paragraph summary into bullet points
    """
    sentences = summary_text.split(". ")
    bullets = [
        "• " + sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 0
    ]
    return "\n".join(bullets)
