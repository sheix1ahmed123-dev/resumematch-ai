from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from app.config import MAX_PDF_BYTES, MAX_PDF_PAGES
from app.services.pdf_parser import PDFInputError, extract_pdf_pages


SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "fake_resume.pdf"


def make_image_pdf(page_count: int = 1) -> bytes:
    """Make a PDF whose visible words are pixels, like a scanned resume."""
    with Image.new("RGB", (240, 80), "white") as page:
        ImageDraw.Draw(page).text((10, 20), "Fictional resume", fill="black")
        with BytesIO() as output:
            page.save(
                output,
                format="PDF",
                save_all=True,
                append_images=[page] * (page_count - 1),
            )
            return output.getvalue()


def test_valid_resume_preserves_skills():
    pages = extract_pdf_pages(SAMPLE.read_bytes())

    assert len(pages) == 1
    assert "Python, SQL, Git, C++, C#, .NET, Node.js" in pages[0].splitlines()


@pytest.mark.parametrize(
    ("content", "expected_code"),
    [
        (b"", "empty_file"),
        (b"FAKE_PRIVATE_MARKER plain text", "invalid_file_type"),
        (b"%PDF-1.4\nFAKE_PRIVATE_MARKER\n", "unreadable_pdf"),
    ],
    ids=["empty-file", "wrong-type", "corrupt-pdf"],
)
def test_invalid_input_returns_safe_error(content, expected_code):
    with pytest.raises(PDFInputError) as error:
        extract_pdf_pages(content)

    assert error.value.code == expected_code
    assert "FAKE_PRIVATE_MARKER" not in str(error.value)


def test_file_one_byte_over_limit_is_rejected():
    content = SAMPLE.read_bytes()
    oversized = content.ljust(MAX_PDF_BYTES + 1, b" ")

    with pytest.raises(PDFInputError) as error:
        extract_pdf_pages(oversized)

    assert error.value.code == "file_too_large"


def test_image_only_pdf_has_no_readable_text():
    with pytest.raises(PDFInputError) as error:
        extract_pdf_pages(make_image_pdf())

    assert error.value.code == "no_readable_text"
    assert "no readable text found" in str(error.value).lower()


def test_pdf_over_page_limit_is_rejected():
    with pytest.raises(PDFInputError) as error:
        extract_pdf_pages(make_image_pdf(MAX_PDF_PAGES + 1))

    assert error.value.code == "too_many_pages"
