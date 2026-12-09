# ResumeMatch AI model notes

## Intended use

ResumeMatch AI helps a person compare their own English-language resume with a job description.
The score is a heuristic keyword and semantic similarity score. It has not been validated
against real recruiter decisions or hiring outcomes. It should not be used for automated hiring decisions.

## How the score is calculated

| Component | Full mode | Lightweight mode |
| --- | ---: | ---: |
| TF-IDF cosine similarity | 40% | 2/3 |
| Semantic similarity | 40% | Disabled |
| Canonical skill overlap | 20% | 1/3 |

TF-IDF fits a vocabulary to each resume and job pair. Full mode also compares embeddings
from all-MiniLM-L6-v2 on CPU. Long documents are split into token chunks and their embeddings
are averaged using chunk lengths. Negative semantic cosine values contribute zero points.

Skill overlap is the number of matched job skills divided by the number of distinct detected
job skills. If no job skills are detected, overlap is unavailable. If job skills are detected
and none match, overlap is zero. Available component weights are normalized to sum to one.
Each contribution is rounded to two decimal places before the contributions are added.

## Reading the dashboard

The skills section shows overlap. Experience keywords compare the detected experience section
with the job using TF-IDF. Education compares explicitly recognized degree labels.
Overall text similarity shows the lexical comparison of the two documents.
An unavailable section is displayed as unavailable. Section scores are diagnostic views;
the component points table explains the final score.

## Verified synthetic example

The one-page fake resume and 215-character sample job share Python and SQL.
The job also mentions Docker and Data quality. Two of four detected job skills match.

| Mode | TF-IDF points | Semantic points | Skill points | Total |
| --- | ---: | ---: | ---: | ---: |
| Lightweight | 22.45 | Disabled | 16.67 | 39.12 |
| Full | 13.47 | 25.53 | 10.00 | 49.00 |

The sanity set contains 13 synthetic pairs, including three invalid inputs.
For Python backend, data analyst and frontend roles, good matches ranked above partial
matches, which ranked above unrelated resumes in both modes. Removing FastAPI and
PostgreSQL from the backend resume lowered its lightweight score from 52.28 to 22.79
and its full score from 62.62 to 39.25.

## Local benchmark

- Machine: Microsoft Windows 11 Home, 12th Gen Intel(R) Core(TM) i5-1240P, 15.6 GiB visible RAM.
- Mode: lightweight. Endpoint: POST /api/analyze on localhost.
- Workload: 20 sequential uploads using one persistent HTTP client.
- Warm-up requests excluded: 1.
- Median latency: 76.82 ms. Nearest-rank p95: 85.24 ms.
- Server working set after warm-up: 351.86 MiB.
- Server working set after measured requests: 359.31 MiB.

The memory readings are process snapshots. Hosted latency, concurrent load and peak memory
require separate measurements. Raw timings are in `benchmark-lightweight.json`.

## Limitations

- Image-only PDFs require selectable text or external OCR before analysis.
- Multi-column layouts can produce an incorrect reading order.
- English-language checks are heuristic and can misclassify mixed or unusual text.
- The catalog contains 390 canonical skills and 139 aliases. Unlisted terms can be missed.
- A missing skill means its listed phrase was not detected in the resume.
- Keyword repetition can inflate similarity. Degree labels and section headings cover common forms only.
- Suggestions use rules based on the extracted text. Users should add only truthful experience.
