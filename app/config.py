import os
from pathlib import Path


MAX_PDF_BYTES = 5 * 1024 * 1024
MAX_PDF_PAGES = 10

MIN_JOB_CHARS = 50
MAX_JOB_CHARS = 10_000
MIN_JOB_WORDS = 5
MIN_DISTINCT_JOB_WORDS = 4
MIN_ENGLISH_HINTS = 2
MIN_ENGLISH_HINT_RATIO = 0.12

SEMANTIC_MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_CACHE = Path(__file__).resolve().parents[1] / ".venv" / "model-cache"

# Product heuristic: equal emphasis on wording and meaning, plus explicit skills.
# Lightweight mode removes semantic similarity and retains the 40:20 ratio.
SCORE_WEIGHTS = {"tfidf": 0.40, "semantic": 0.40, "skills": 0.20}


def get_mode() -> str:
    mode = os.getenv("RESUMEMATCH_MODE", "full").strip().lower()
    if mode not in {"full", "lightweight"}:
        raise ValueError("RESUMEMATCH_MODE must be full or lightweight.")
    return mode
