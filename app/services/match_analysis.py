import re

import numpy as np

from app.services.score_breakdown import build_score_breakdown
from app.services.scorer import skill_overlap, tfidf_similarity
from app.services.section_detector import detect_sections


DEGREES = {
    "bachelor": r"\b(?:bachelor(?:['\u2019]s|s)?|b\.?sc|b\.?s)\b",
    "master": r"\b(?:master(?:['\u2019]s|s)?|m\.?sc|m\.?s)\b",
    "doctorate": r"\b(?:doctorate|doctoral|ph\.?d)\b",
    "associate": r"\bassociate(?:['\u2019]s)?\s+degree\b",
}


def degree_labels(text: str) -> set[str]:
    # Keep short forms case-sensitive: lowercase "ms" can mean milliseconds.
    labels = set()
    for name, pattern in DEGREES.items():
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            token = match.group().replace(".", "")
            if token.lower() in {"bs", "ms"} and not token.isupper():
                continue
            labels.add(name)
    return labels


def document_embedding(model, text):
    tokenizer = model.tokenizer
    ids = tokenizer.encode(text, add_special_tokens=False, truncation=False)
    if not ids:
        return None

    size = model.max_seq_length - tokenizer.num_special_tokens_to_add(pair=False)
    chunks = [ids[start:start + size] for start in range(0, len(ids), size)]
    texts = tokenizer.batch_decode(chunks, skip_special_tokens=True)
    vectors = model.encode(
        texts, batch_size=8, normalize_embeddings=True,
        convert_to_numpy=True, show_progress_bar=False,
    )
    average = np.average(vectors, axis=0, weights=[len(chunk) for chunk in chunks])
    norm = np.linalg.norm(average)
    return average / norm if norm else None


def semantic_similarity(model, resume_text, job_text):
    resume_vector = document_embedding(model, resume_text)
    job_vector = document_embedding(model, job_text)
    if resume_vector is None or job_vector is None:
        return None
    cosine = float(np.dot(resume_vector, job_vector))
    # A negative cosine contributes zero match points on the 0-1 scale.
    return float(np.clip(cosine, 0.0, 1.0))


def percent(value):
    return None if value is None else round(100 * value, 2)


def analyze_match(cleaned_resume, job_text, extractor, mode, semantic_model=None):
    if mode == "full" and semantic_model is None:
        raise ValueError("Full mode requires a loaded semantic model.")

    resume_text = cleaned_resume.cleaned_text
    sections = detect_sections(resume_text)
    resume_skills = set(extractor.extract(resume_text))
    job_skills = set(extractor.extract(job_text))

    lexical = tfidf_similarity(cleaned_resume.matching_text, job_text)
    skills = skill_overlap(resume_skills, job_skills)
    semantic = None
    if mode == "full":
        semantic = semantic_similarity(semantic_model, resume_text, job_text)

    result = build_score_breakdown(mode, lexical, semantic, skills)

    experience = sections.get("experience", "")
    education = sections.get("education", "")
    requested_degrees = degree_labels(job_text)
    education_overlap = None
    if education and requested_degrees:
        education_overlap = skill_overlap(degree_labels(education), requested_degrees)

    result.update({
        "matched_skills": sorted(resume_skills & job_skills, key=str.casefold),
        "missing_skills": sorted(job_skills - resume_skills, key=str.casefold),
        "section_scores": {
            "skills": percent(skills),
            "experience_keywords": percent(tfidf_similarity(experience, job_text)),
            "education": percent(education_overlap),
            "overall_text_similarity": percent(lexical),
        },
    })
    return result
