from datetime import datetime, timezone
from uuid import UUID

from app.models.schemas import AnalysisResponse
from app.services.job_validator import validate_job_description
from app.services.match_analysis import analyze_match
from app.services.pdf_parser import PDFInputError, extract_pdf_pages
from app.services.suggestions import build_suggestions
from app.services.text_cleaner import clean_resume_pages


def analyze_submission(
    pdf_bytes: bytes,
    job_description: str,
    trace_id: UUID,
    mode: str,
    extractor,
    semantic_model=None,
) -> AnalysisResponse:
    # Reject an invalid job before spending CPU time parsing the PDF.
    job = validate_job_description(job_description)
    resume = clean_resume_pages(extract_pdf_pages(pdf_bytes))

    # A PDF containing only page labels can become empty after cleaning.
    if not resume.cleaned_text.strip():
        raise PDFInputError(
            "no_readable_text",
            "No readable text found after removing page labels.",
        )

    match = analyze_match(resume, job, extractor, mode, semantic_model)
    suggestions = build_suggestions(
        resume.cleaned_text, job, match["missing_skills"], extractor
    )

    return AnalysisResponse(
        **match,
        suggestions=suggestions,
        scored_at=datetime.now(timezone.utc),
        trace_id=trace_id,
    )
