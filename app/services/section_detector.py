SECTION_HEADINGS = {
    "summary": ("summary", "professional summary", "profile", "career objective"),
    "skills": ("skills", "technical skills", "core skills", "key skills"),
    "experience": (
        "experience", "work experience", "professional experience",
        "employment history", "internships",
    ),
    "education": ("education", "academic background", "educational qualifications"),
    "projects": ("projects", "personal projects", "academic projects", "selected projects"),
}

HEADING_LOOKUP = {
    heading: section
    for section, headings in SECTION_HEADINGS.items()
    for heading in headings
}

# These common headings end the current section.
OTHER_HEADINGS = {
    "certifications", "awards", "publications", "languages",
    "interests", "references", "volunteering", "volunteer experience",
}


def detect_sections(cleaned_text: str) -> dict[str, str]:
    """Group text under recognized headings in the order they appear."""
    sections: dict[str, list[str]] = {}
    current = None

    for raw_line in cleaned_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        label, separator, inline_text = line.partition(":")
        heading = " ".join(label.casefold().split())

        if heading in HEADING_LOOKUP:
            current = HEADING_LOOKUP[heading]
            sections.setdefault(current, [])
            if separator and inline_text.strip():
                sections[current].append(inline_text.strip())
        elif heading in OTHER_HEADINGS:
            current = None
        elif current is not None:
            sections[current].append(line)

    return {name: "\n".join(lines) for name, lines in sections.items()}
