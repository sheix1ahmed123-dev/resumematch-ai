from pathlib import Path

from app.services.pdf_parser import extract_pdf_pages
from app.services.text_cleaner import clean_resume_pages


def test_normalizes_unicode_and_spacing_and_keeps_original():
    raw = "Skills\r\n  \uff30ython\t SQL\u00a0 Git  "
    result = clean_resume_pages([raw])

    assert result.original_text == raw
    assert result.cleaned_text == "Skills\nPython SQL Git"
    assert result.matching_text == "skills\npython sql git"


def test_removes_repeated_header_and_page_labels():
    pages = [
        "Taylor Sample\nExperience\nCompleted 12 projects\nPage 1 of 2",
        "Taylor Sample\nEducation\nGraduated in 2024\nPage 2 of 2",
    ]
    result = clean_resume_pages(pages)

    assert result.cleaned_text == (
        "Taylor Sample\nExperience\nCompleted 12 projects\n\n"
        "Education\nGraduated in 2024"
    )
    assert "Page 2 of 2" in result.original_text


def test_preserves_different_headings_and_standalone_year():
    pages = ["Experience\nBuilt 3 tools\n1", "Education\n2024\n2"]
    result = clean_resume_pages(pages)

    assert result.cleaned_text == "Experience\nBuilt 3 tools\n\nEducation\n2024"


def test_real_sample_preserves_skill_punctuation():
    sample = Path(__file__).resolve().parents[1] / "samples" / "fake_resume.pdf"
    pages = extract_pdf_pages(sample.read_bytes())
    result = clean_resume_pages(pages)

    assert "Python, SQL, Git, C++, C#, .NET, Node.js" in result.cleaned_text
    assert "python, sql, git, c++, c#, .net, node.js" in result.matching_text
