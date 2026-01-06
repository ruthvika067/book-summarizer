# models/summarizer.py

import torch
import time
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from config.settings import (
    SUMMARIZATION_MODEL_NAME,
    SUMMARY_LENGTHS,
    NUM_BEAMS,
    USE_GPU_IF_AVAILABLE
)
from utils.cache import get_cached_summary, save_summary_to_cache


class Summarizer:
    def __init__(self, model_name: str = SUMMARIZATION_MODEL_NAME):
        self.model_name = model_name
        self.device = 0 if torch.cuda.is_available() and USE_GPU_IF_AVAILABLE else -1

        try:
            print(f"Loading summarization model: {model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

            self.pipeline = pipeline(
                "summarization",
                model=self.model,
                tokenizer=self.tokenizer,
                device=self.device
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load summarization model: {e}")

    # ----------------------------------------------------
    # Chunk-level summarization
    # ----------------------------------------------------
    def summarize_chunk(self, text: str, length_option="medium"):
        params = SUMMARY_LENGTHS[length_option]

        # Check cache
        cached = get_cached_summary(text, params)
        if cached:
            return cached["summary_text"]

        input_ids = self.tokenizer.encode(text, return_tensors="pt", truncation=True)
        input_length = input_ids.shape[1]

        # Dynamically scale output length
        max_length = min(params["max_length"], int(input_length * 0.3))
        min_length = min(params["min_length"], int(max_length * 0.5))

        try:
            summary = self.pipeline(
                text,
                max_length=max_length,
                min_length=min_length,
                num_beams=NUM_BEAMS,
                do_sample=False,
                early_stopping=True
            )[0]["summary_text"]
        except Exception as e:
            raise RuntimeError(f"Summarization failed: {e}")

        summary = self.post_process_summary(summary)

        save_summary_to_cache(
            text,
            params,
            {"summary_text": summary}
        )

        return summary

    # ----------------------------------------------------
    # Combine chunk summaries (hierarchical summarization)
    # ----------------------------------------------------
    def combine_chunk_summaries(self, summaries: list, length_option="medium"):
        combined_text = " ".join(summaries)

        if len(combined_text.split()) > 1000:
            return self.summarize_chunk(combined_text, length_option)

        return combined_text

    # ----------------------------------------------------
    # Final post-processing
    # ----------------------------------------------------
    def post_process_summary(self, text: str):
        lines = text.split(". ")
        seen = set()
        cleaned = []

        for line in lines:
            norm = line.lower().strip()
            if norm not in seen:
                seen.add(norm)
                cleaned.append(line.strip())

        final_text = ". ".join(cleaned)
        if not final_text.endswith("."):
            final_text += "."

        return final_text
