# utils/cache.py

import hashlib
import json
import os
from config.settings import CACHE_DIR

os.makedirs(CACHE_DIR, exist_ok=True)

def _hash_key(text: str, params: dict) -> str:
    key = text + json.dumps(params, sort_keys=True)
    return hashlib.sha256(key.encode("utf-8")).hexdigest()

def get_cached_summary(text: str, params: dict):
    key = _hash_key(text, params)
    path = os.path.join(CACHE_DIR, f"{key}.json")

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    return None

def save_summary_to_cache(text: str, params: dict, summary_data: dict):
    key = _hash_key(text, params)
    path = os.path.join(CACHE_DIR, f"{key}.json")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)
