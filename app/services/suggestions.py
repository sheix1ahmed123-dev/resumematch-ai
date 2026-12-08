import re

from app.services.section_detector import detect_sections


SHORT_RESUME_WORDS = 150
LONG_RESUME_WORDS = 1200
EXPECTED_SECTIONS = ("summary", "projects", "education", "skills")
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\w)\+?\d(?:[\s().-]*\d){6,14}(?!\w)")
DATE_RANGE = re.compile(r"\b(?:19|20)\d{2}\s*[-\u2013\u2014]\s*(?:19|20)\d{2}\b")
METRIC = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:%|percent\b|hours?\b|minutes?\b|seconds?\b|"
    r"users?\b|customers?\b|reports?\b|scripts?\b|tools?\b|projects?\b|"
    r"requests?\b|records?\b|fields?\b|[A-Za-z-]+\s+(?:scripts?|fields?)\b)",
    re.IGNORECASE,
)
WEAK_OPENING = re.compile(
    r"^\s*[-*\u2022]?\s*(?:responsible for|helped with|worked on)\b",
    re.IGNORECASE | re.MULTILINE,
)
REQUIRED = re.compile(r"\b(?:required|mandatory|must have|must-have|essential)\b", re.I)
QUALIFIER = re.compile(
    r"\b(?:not required|not mandatory|not essential|preferred|optional|nice to have)\b",
    re.I,
)


def explicitly_required_skills(job_text, extractor):
    required = set()
    # Split at sentence boundaries, preserving punctuation inside Node.js and .NET.
    for clause in re.split(r"(?<=[.!?])\s+|[;\n]+", job_text):
        if REQUIRED.search(clause) and not QUALIFIER.search(clause):
            required.update(extractor.extract(clause))
    return required


def build_suggestions(resume_text, job_text, missing_skills, extractor):
    sections = detect_sections(resume_text)
    suggestions = []

    def add(priority, action, reason):
        suggestions.append({"priority": priority, "action": action, "reason": reason})

    required = explicitly_required_skills(job_text, extractor)
    for skill in sorted(set(missing_skills), key=str.casefold):
        if skill in required:
            add("High", f"If you have used {skill}, add a concrete example.",
                f"The job explicitly requests {skill}; no matching resume phrase was detected.")
        else:
            add("Medium", f"If relevant to your experience, show how you used {skill}.",
                f"The job mentions {skill}; no matching resume phrase was detected.")

    for name in EXPECTED_SECTIONS:
        if not sections.get(name):
            add("Low", f"Review the {name} section.",
                f"No content under a recognized {name} heading was detected.")

    evidence = "\n".join(sections.get(name, "") for name in ("experience", "projects"))
    if evidence.strip() and not METRIC.search(evidence):
        add("Medium", "Add a truthful measure of scope or impact where available.",
            "No number paired with a recognized measure was detected in experience or projects.")

    if WEAK_OPENING.search(evidence):
        add("Low", "Start the bullet with the specific action you took.",
            "An experience or project line begins with a phrase such as 'worked on'.")

    if not EMAIL.search(resume_text) and not PHONE.search(DATE_RANGE.sub(" ", resume_text)):
        add("Medium", "Check that your preferred contact method is readable.",
            "No email address or phone-like number was detected in the extracted text.")

    word_count = len(resume_text.split())
    if word_count < SHORT_RESUME_WORDS:
        add("Low", "Check whether more relevant evidence would help the reader.",
            f"The extracted resume contains {word_count} words, below the {SHORT_RESUME_WORDS}-word guideline.")
    elif word_count > LONG_RESUME_WORDS:
        add("Low", "Review less relevant detail and repeated points.",
            f"The extracted resume contains {word_count} words, above the {LONG_RESUME_WORDS}-word guideline.")

    return sorted(suggestions, key=lambda item: PRIORITY_ORDER[item["priority"]])
