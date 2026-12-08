import re
import unicodedata

from app.config import (
    MAX_JOB_CHARS,
    MIN_DISTINCT_JOB_WORDS,
    MIN_ENGLISH_HINT_RATIO,
    MIN_ENGLISH_HINTS,
    MIN_JOB_CHARS,
    MIN_JOB_WORDS,
)


ENGLISH_HINTS = frozenset("""
    a an and are as at be by for from in is of on or our the their
    this to we will with you your
    ability analyst applicants applications build building candidate
    collaborate customer data deliver design develop developer developing
    development duties engineer engineering ensure experience experienced
    hiring implement join knowledge lead maintain manage manager must
    operations preferred provide quality reports required requirements
    responsibilities responsible role seeking services skills software
    solutions strong support systems team testing tools work working write
""".split())


class JobInputError(ValueError):
    """An input error with a fixed message safe for the API response."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def validate_job_description(raw: str) -> str:
    if len(raw) > MAX_JOB_CHARS:
        raise JobInputError("job_too_long", "Use at most 10,000 characters.")

    text = unicodedata.normalize("NFKC", raw)
    text = " ".join(text.split())
    if len(text) < MIN_JOB_CHARS:
        raise JobInputError("job_too_short", "Enter at least 50 characters.")
    if len(text) > MAX_JOB_CHARS:
        raise JobInputError("job_too_long", "Use at most 10,000 characters.")

    # Count Unicode words so non-English text also contributes to the denominator.
    words = re.findall(r"[^\W\d_]+", text.casefold())
    distinct = set(words)
    if len(words) < MIN_JOB_WORDS or len(distinct) < MIN_DISTINCT_JOB_WORDS:
        raise JobInputError(
            "job_unreadable", "Enter a readable description of the role and its duties."
        )

    hint_count = sum(word in ENGLISH_HINTS for word in words)
    if (
        len(distinct & ENGLISH_HINTS) < MIN_ENGLISH_HINTS
        or hint_count / len(words) < MIN_ENGLISH_HINT_RATIO
    ):
        raise JobInputError(
            "job_language", "Please describe the role and its duties in English."
        )

    return text
