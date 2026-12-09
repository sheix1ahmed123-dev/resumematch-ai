# ResumeMatch AI

**Live demo:** [Open ResumeMatch AI](https://resumematch-ai-production-2bf211d4.up.railway.app/)  
**Local demo:** Open `http://127.0.0.1:8000/` after starting the server below.

Compare a PDF resume with an English job description. The dashboard shows where the wording
and skills overlap, which job skills were not detected, and how each component contributed
to the match score.

![Resume upload form](docs/screenshots/upload-form.png)

## Features

- PDF upload with drag-and-drop, size preview and inline validation.
- CPU scoring in full and lightweight modes.
- Matching against 390 canonical skills and 139 aliases, including C++, C#, .NET and Node.js.
- Section scores, matched and missing skills, prioritized suggestions and a component breakdown.
- Dark mode and a print-friendly report that the browser can save as PDF.

![Results dashboard](docs/screenshots/match-results.png)

### Sample walkthrough

![Upload form and sample analysis](docs/demo.gif)

## Architecture

```text
Browser: HTML, CSS, JavaScript, Chart.js
                 |
                 | PDF + job description (multipart)
                 v
          FastAPI /api/analyze
                 |
        Validate and parse in memory
                 |
       Clean text and detect sections
                 |
        spaCy skill phrase matching
                 |
       +---------+----------+
       |                    |
   TF-IDF + skills      Semantic embeddings
   (both modes)         (full mode only)
       |                    |
       +---------+----------+
                 |
       Score breakdown + suggestions
                 |
          JSON response to browser
```

**Stack:** Python, FastAPI, Uvicorn, Pydantic, pdfplumber, spaCy, scikit-learn,
sentence-transformers, CPU PyTorch, plain JavaScript and Chart.js. Tests use pytest.

## Windows PowerShell setup

The verified development environment used Windows 11 and Python 3.10.11.
Open PowerShell in the repository root, the folder containing `requirements.txt`.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

### Run the lightweight demo

```powershell
$env:RESUMEMATCH_MODE = "lightweight"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open `http://127.0.0.1:8000/`. Choose `samples\fake_resume.pdf`, paste the contents
of `samples\sample_job_description.txt`, and click **Analyze resume**. The verified
lightweight result is **39.12/100**. The upload and dashboard work at the same origin.
Chart.js loads from a CDN; the dashboard also shows section values as text.

### Run full mode

The first download includes approximately 91 MB of model weights plus tokenizer and
configuration files. On the development PC, the initial download and load took 32.87 s.
Allow extra time for a slower connection. Run this once from the repository root:

```powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu', cache_folder=str(Path('.venv/model-cache').resolve()))"
```

Stop the running server with **Ctrl+C**, then run:

```powershell
$env:RESUMEMATCH_MODE = "full"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

The server loads the cached model once per process at startup. Full mode is the default
when the flag is unset. The verified full-mode score for the same sample is **49.00/100**.

## Scoring

Each available component has a value between 0 and 1.

| Component | Full weight | Lightweight weight |
| --- | ---: | ---: |
| TF-IDF cosine similarity | 0.40 | 2/3 |
| Semantic cosine similarity | 0.40 | Disabled |
| Detected skill overlap | 0.20 | 1/3 |

Skill overlap = matched job skills / distinct detected job skills. When no job skills
are detected, overlap is unavailable. When job skills are detected and none match, it is zero.
The scorer normalizes the weights of the available components. It rounds each weighted
contribution to two decimal places and sums the displayed points.

For the sample in lightweight mode: **22.45 TF-IDF points + 16.67 skill points = 39.12**.
Education is unavailable because the sample job specifies no recognized degree label.
Section scores provide additional detail and are not added again to the final score.

This score is a heuristic measure of textual and skill similarity. It has not been validated
against recruiter decisions or hiring outcomes. The app is intended for individual resume review.

## API

Interactive documentation: `http://127.0.0.1:8000/docs`. [Saved OpenAPI schema](docs/openapi.json).

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check that the API responds |
| GET | `/api/ready` | Check resources required by the selected mode |
| POST | `/api/analyze` | Analyze a PDF and job description |

With the server running, open a second PowerShell window in the repository root:

```powershell
curl.exe -sS -F "resume=@samples/fake_resume.pdf;type=application/pdf" -F "job_description=<samples/sample_job_description.txt" http://127.0.0.1:8000/api/analyze
```

Example response from the synthetic sample. Each request gets its own timestamp and trace ID.

```json
{
  "score": 39.12,
  "mode": "lightweight",
  "components": {
    "tfidf": {
      "value": 0.33675243614908756,
      "weight": 0.6666666666666666,
      "points": 22.45,
      "status": "used"
    },
    "semantic": {
      "value": null,
      "weight": 0.0,
      "points": 0.0,
      "status": "disabled"
    },
    "skills": {
      "value": 0.5,
      "weight": 0.3333333333333333,
      "points": 16.67,
      "status": "used"
    }
  },
  "matched_skills": [
    "Python",
    "SQL"
  ],
  "missing_skills": [
    "Data quality",
    "Docker"
  ],
  "section_scores": {
    "skills": 50.0,
    "experience_keywords": 26.62,
    "education": null,
    "overall_text_similarity": 33.68
  },
  "suggestions": [
    {
      "priority": "High",
      "action": "If you have used Docker, add a concrete example.",
      "reason": "The job explicitly requests Docker; no matching resume phrase was detected."
    },
    {
      "priority": "Medium",
      "action": "If relevant to your experience, show how you used Data quality.",
      "reason": "The job mentions Data quality; no matching resume phrase was detected."
    },
    {
      "priority": "Low",
      "action": "Check whether more relevant evidence would help the reader.",
      "reason": "The extracted resume contains 67 words, below the 150-word guideline."
    }
  ],
  "scored_at": "2026-12-09T03:45:44.946706Z",
  "trace_id": "70893178-546f-44e5-b257-6e479cf5cb1a"
}
```

Errors contain `code`, `message` and `trace_id`. Examples include an unreadable or image-only
PDF, an invalid job description, an unsupported file type and a request over the size limit.

## Privacy and input limits

- Uploaded PDFs are processed in memory. The app does not persist resume files or analysis history.
- Request logs record trace ID, timing, status and error type. Run Uvicorn with `--no-access-log`
  as shown above. Hosted infrastructure logging requires a separate deployment check.
- PDF limit: 5 MiB and 10 pages. Job description: 50 to 10,000 characters.
- The request has a separate size cap to allow for the job text and multipart headers.
- Use the fictional sample for demonstrations. Keep real resumes in the ignored
  `private-resumes/` directory and test them only locally.
- The browser stores the theme preference. Saving the report as PDF is a user action.

## Testing and measured results

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests -q
```

To include full-mode sanity checks, first download the model as documented above:

```powershell
$env:RUN_FULL_MODEL_TESTS = "1"
.\.venv\Scripts\python.exe -m pytest .\tests -q
```

Verified fresh Windows environment with the model cache available: **95 passed, 1 warning
in 60.31 s**. The warning was a dependency deprecation warning in FastAPI telemetry.
Across 13 synthetic pairs, the sanity suite checked role-specific ordering, removal of
skills and rejection of invalid input. These checks measure expected behavior.

Local lightweight benchmark on Microsoft Windows 11 Home, 12th Gen Intel(R) Core(TM) i5-1240P, 15.6 GiB RAM: **20 sequential uploads**, **p50 76.82 ms**, **p95 85.24 ms**. One warm-up request was excluded. Uvicorn working-set snapshots were 351.86 MiB after warm-up and 359.31 MiB after the final request.

[Raw benchmark timings](docs/benchmark-lightweight.json) ? [Model notes and sanity results](docs/model-notes.md)

## Project structure

```text
app/                  API routes, configuration, schemas and NLP services
app/data/skills.json  Canonical skills and aliases
static/               Browser UI, styles and dashboard scripts
samples/              Fictional resume and sample job description
tests/                Automated tests and synthetic sanity cases
docs/                 API schema, model notes, benchmark and demo assets
Dockerfile            Lightweight deployment image
render.yaml           Render service configuration
PROJECT_STATE.md      Development progress and verification history
```

## Deployment status

ResumeMatch AI is deployed on Railway in lightweight mode. On 9 December 2026,
the live readiness endpoint reported that the skill extractor was loaded.
A multipart upload of the repository's fictional PDF and sample job description
returned HTTP 200 and a score of 39.12/100. Python and SQL matched; Data quality
and Docker were detected only in the job description.

The live demo currently uses Railway trial resources. Availability depends on
the remaining trial allowance. The Windows setup above also runs the demo locally.

## Limitations and future improvements

Image-only PDFs require OCR before upload. Multi-column layouts can disrupt reading order.
English checks, section headings and skill aliases can miss valid wording. Keyword stuffing
can inflate similarity. The app should not be used for automated hiring decisions.

Potential improvements include DOCX input, multilingual matching, optional LLM-assisted
suggestions with explicit privacy controls, and job-board integration.
