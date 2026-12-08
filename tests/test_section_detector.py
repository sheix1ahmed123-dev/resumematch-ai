from pathlib import Path

from app.services.pdf_parser import extract_pdf_pages
from app.services.section_detector import detect_sections
from app.services.text_cleaner import clean_resume_pages


def test_fake_pdf_detects_all_five_sections():
    sample = Path(__file__).resolve().parents[1] / "samples" / "fake_resume.pdf"
    cleaned = clean_resume_pages(extract_pdf_pages(sample.read_bytes()))
    sections = detect_sections(cleaned.cleaned_text)

    assert set(sections) == {"summary", "skills", "experience", "projects", "education"}
    assert sections["skills"] == "Python, SQL, Git, C++, C#, .NET, Node.js"
    assert "Built 3 Python scripts" in sections["experience"]
    assert "12 data fields" in sections["projects"]
    assert "BSc Computer Science" in sections["education"]
    assert "taylor@example.com" not in sections["summary"]


def test_aliases_inline_content_and_repeated_headings():
    text = "TECHNICAL SKILLS: C++, C#\nWork Experience:\nBuilt tools.\nSkills: .NET"
    assert detect_sections(text) == {
        "skills": "C++, C#\n.NET",
        "experience": "Built tools.",
    }


def test_sentence_does_not_start_a_new_section():
    text = "Profile\nExperience with Python helped me build tools."
    assert detect_sections(text) == {
        "summary": "Experience with Python helped me build tools."
    }


def test_other_heading_ends_section():
    text = "Skills: Python\nLanguages\nEnglish\nEducation: Example degree"
    assert detect_sections(text) == {
        "skills": "Python",
        "education": "Example degree",
    }


def test_distinguishes_empty_heading_from_absent_heading():
    assert detect_sections("Education\nProjects: Reporting tool") == {
        "education": "",
        "projects": "Reporting tool",
    }
    assert detect_sections("Built a reporting tool using Python.") == {}
