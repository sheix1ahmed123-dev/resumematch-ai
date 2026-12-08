from collections.abc import Collection

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Keep technical terms such as C++, C#, .NET and Node.js as distinct tokens.
TOKEN_PATTERN = r"(?u)(?:\.\w+|\w+(?:\.\w+)*(?:\+\+|#)?)"


def tfidf_similarity(resume_text: str, job_text: str) -> float | None:
    vectorizer = TfidfVectorizer(token_pattern=TOKEN_PATTERN)
    tokenize = vectorizer.build_analyzer()

    if not tokenize(resume_text) or not tokenize(job_text):
        return None

    vectors = vectorizer.fit_transform([resume_text, job_text])
    similarity = float(cosine_similarity(vectors[0], vectors[1])[0, 0])
    return min(1.0, max(0.0, similarity))


def skill_overlap(
    resume_skills: Collection[str], job_skills: Collection[str]
) -> float | None:
    """Use the canonical skill names returned by SkillExtractor."""
    required = set(job_skills)
    if not required:
        return None

    matched = required.intersection(resume_skills)
    return len(matched) / len(required)
