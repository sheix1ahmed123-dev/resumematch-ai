from io import BytesIO

import pdfplumber
from pdfminer.pdfdocument import PDFEncryptionError, PDFPasswordIncorrect

from app.config import MAX_PDF_BYTES, MAX_PDF_PAGES


class PDFInputError(ValueError):
    """A PDF input problem with a message safe to return to the user."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def extract_pdf_pages(content: bytes) -> list[str]:
    """Read uploaded PDF bytes in memory and preserve page boundaries."""
    if not content:
        raise PDFInputError("empty_file", "The uploaded file is empty.")

    if len(content) > MAX_PDF_BYTES:
        raise PDFInputError("file_too_large", "The PDF exceeds the 5 MB limit.")

    if not content.startswith(b"%PDF-"):
        raise PDFInputError("invalid_file_type", "Please upload a PDF file.")

    try:
        with pdfplumber.open(BytesIO(content)) as document:
            pages = document.pages
            if len(pages) > MAX_PDF_PAGES:
                raise PDFInputError(
                    "too_many_pages",
                    f"Please upload a PDF with at most {MAX_PDF_PAGES} pages.",
                )

            page_texts = [page.extract_text() or "" for page in pages]

    except PDFInputError:
        raise
    except (PDFPasswordIncorrect, PDFEncryptionError):
        raise PDFInputError(
            "protected_pdf", "Please upload a PDF without password protection."
        ) from None
    except Exception:
        # Parser errors may contain input details. Return only a fixed message.
        raise PDFInputError(
            "unreadable_pdf", "The PDF could not be read. Please export it again."
        ) from None

    if not any(text.strip() for text in page_texts):
        raise PDFInputError(
            "no_readable_text",
            "No readable text found. Please upload a PDF with selectable text.",
        )

    return page_texts
