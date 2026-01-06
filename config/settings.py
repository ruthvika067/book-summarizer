# config/settings.py

SUMMARIZATION_MODEL_NAME = "facebook/bart-large-cnn"

# Chunking + summarization defaults
DEFAULT_CHUNK_SUMMARY_RATIO = 0.3
SUMMARY_LENGTHS = {
    "short":  {"max_length": 150, "min_length": 50},
    "medium": {"max_length": 300, "min_length": 100},
    "long":   {"max_length": 500, "min_length": 150},
}

# Caching
ENABLE_SUMMARY_CACHE = True
CACHE_DIR = "data/cache"

# Performance
NUM_BEAMS = 4
USE_GPU_IF_AVAILABLE = True
