# Upload limits are checked before text extraction.
MAX_PDF_BYTES = 5 * 1024 * 1024
MAX_PDF_PAGES = 10

# Job-description length limits from the project requirements.
MIN_JOB_CHARS = 50
MAX_JOB_CHARS = 10_000

# Lightweight readability checks for English job descriptions.
MIN_JOB_WORDS = 5
MIN_DISTINCT_JOB_WORDS = 4
MIN_ENGLISH_HINTS = 2
MIN_ENGLISH_HINT_RATIO = 0.12
