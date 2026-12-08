import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class CleanedResume:
    original_text: str
    cleaned_text: str
    matching_text: str


def _is_page_label(line: str, number: int, total: int) -> bool:
    label = line.casefold()
    return label in {
        str(number),
        f"page {number}",
        f"page {number} of {total}",
        f"{number}/{total}",
        f"page {number}/{total}",
    }


def clean_resume_pages(pages: list[str]) -> CleanedResume:
    cleaned_pages = []

    for number, page in enumerate(pages, start=1):
        lines = []
        for raw_line in page.splitlines():
            normalized = unicodedata.normalize("NFKC", raw_line)
            line = re.sub(r"\s+", " ", normalized).strip()
            if line:
                lines.append(line)

        if lines and _is_page_label(lines[0], number, len(pages)):
            lines.pop(0)
        if lines and _is_page_label(lines[-1], number, len(pages)):
            lines.pop()

        cleaned_pages.append(lines)

    # Keep the first copy of a header shared by every page.
    if len(cleaned_pages) >= 2 and all(len(lines) >= 2 for lines in cleaned_pages):
        first_header = cleaned_pages[0][0]
        if all(lines[0] == first_header for lines in cleaned_pages):
            for lines in cleaned_pages[1:]:
                lines.pop(0)

    cleaned_text = "\n\n".join("\n".join(lines) for lines in cleaned_pages if lines)
    return CleanedResume(
        original_text="\n\f\n".join(pages),
        cleaned_text=cleaned_text,
        matching_text=cleaned_text.casefold(),
    )
