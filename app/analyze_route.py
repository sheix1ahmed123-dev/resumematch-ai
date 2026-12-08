import logging
from time import perf_counter
from uuid import uuid4

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from app.config import MAX_PDF_BYTES
from app.models.schemas import AnalysisResponse, ErrorResponse
from app.services.analysis import analyze_submission
from app.services.job_validator import JobInputError
from app.services.pdf_parser import PDFInputError


logger = logging.getLogger("resumematch.requests")
logger.setLevel(logging.INFO)

# These parser libraries may include input-derived details in diagnostic records.
# The route emits its own fixed error codes instead.
for namespace in ("pdfminer", "pdfplumber", "python_multipart", "multipart"):
    parser_logger = logging.getLogger(namespace)
    parser_logger.addHandler(logging.NullHandler())
    parser_logger.propagate = False


def log_request(trace_id, started, status, error_code):
    logger.info(
        "trace_id=%s duration_ms=%.2f status=%d error_type=%s",
        trace_id, (perf_counter() - started) * 1000, status, error_code,
    )


router = APIRouter()
MAX_REQUEST_BYTES = MAX_PDF_BYTES + 64 * 1024


class MemoryFormParser(MultiPartParser):
    # The entire request is capped below this threshold before multipart parsing.
    spool_max_size = MAX_REQUEST_BYTES + 1


FORM_SCHEMA = {
    "requestBody": {
        "required": True,
        "content": {
            "multipart/form-data": {
                "schema": {
                    "type": "object",
                    "required": ["resume", "job_description"],
                    "additionalProperties": False,
                    "properties": {
                        "resume": {"type": "string", "format": "binary"},
                        "job_description": {
                            "type": "string", "minLength": 50, "maxLength": 10000
                        },
                    },
                }
            }
        },
    }
}


@router.post(
    "/api/analyze",
    response_model=AnalysisResponse,
    openapi_extra=FORM_SCHEMA,
    responses={code: {"model": ErrorResponse} for code in (400, 413, 415, 422, 500)},
)
async def analyze(request: Request):
    trace_id = uuid4()
    started = perf_counter()

    def error(status, code, message):
        log_request(trace_id, started, status, code)
        payload = ErrorResponse(code=code, message=message, trace_id=trace_id)
        return JSONResponse(payload.model_dump(mode="json"), status_code=status)

    media_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if media_type != "multipart/form-data":
        return error(415, "invalid_form_type", "Send the PDF and job description as multipart form data.")

    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_REQUEST_BYTES:
            return error(413, "request_too_large", "The upload request exceeds the size limit.")
        body.extend(chunk)

    async def form_stream():
        yield bytes(body)
        yield b""

    try:
        form = await MemoryFormParser(
            request.headers, form_stream(), max_files=1, max_fields=1
        ).parse()
    except (MultiPartException, ValueError, KeyError):
        return error(400, "invalid_form", "The upload form could not be read.")
    finally:
        body.clear()

    try:
        if sorted(key for key, _ in form.multi_items()) != ["job_description", "resume"]:
            return error(422, "invalid_fields", "Provide one resume and one job description.")

        upload = form["resume"]
        job = form["job_description"]
        if not isinstance(upload, UploadFile) or not isinstance(job, str):
            return error(422, "invalid_fields", "Provide a PDF file and a text job description.")

        file_type = (upload.content_type or "").split(";", 1)[0].strip().lower()
        if file_type not in {"application/pdf", "application/octet-stream"}:
            return error(415, "invalid_file_type", "Please upload a PDF file.")

        content = await upload.read(MAX_PDF_BYTES + 1)
        state = request.app.state
        result = await run_in_threadpool(
            analyze_submission, content, job, trace_id, state.mode,
            state.skill_extractor, state.semantic_model,
        )
        log_request(trace_id, started, 200, "none")
        return result
    except PDFInputError as exc:
        status = {"file_too_large": 413, "invalid_file_type": 415}.get(exc.code, 422)
        return error(status, exc.code, str(exc))
    except JobInputError as exc:
        return error(422, exc.code, str(exc))
    except Exception:
        return error(500, "analysis_failed", "The analysis could not be completed.")
    finally:
        await form.close()
