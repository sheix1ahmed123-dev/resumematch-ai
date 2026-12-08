# ResumeMatch AI - Project State

## Current phase and progress
- Deadline: 13 December 2026. Last verified session: 8 December 2026.
- Phase 0: 5/5 complete.
- Phase 1: steps 1.1, 1.2 and 1.3 complete. Next step: 1.4.
- Project: 8/30 steps complete, 22 remaining.
- Phase sizes: Phase 0 = 5, Phase 1 = 6, Phase 2 = 6, Phase 3 = 5, Phase 4 = 5, Phase 5 = 3.

## Working method
- Chat-only guidance in Roman Urdu mixed with simple English.
- Give full PowerShell blocks or complete file contents. Verify results from pasted output.
- PowerShell 1 is for the local server. PowerShell 2 is for setup, tests and Git.
- At each step end, report the step number and phase/project counts.
- Wait for phase-boundary confirmation. Wait for "extraction approved" before building the scorer.

## Environment
- Windows 11, CPU-only. Python 3.10.11 in .venv.
- Project root: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Git 2.56.1.windows.2, branch main. VS Code 1.149.0 x64.
- Initial check: 211.4 GB disk free, 15.6 GB total RAM, 4.5 GB available.

## Decisions log
- 2026-12-08: Use the Desktop project folder requested by the developer.
- 2026-12-08: Keep local commits during development and upload to private GitHub near the end.
- 2026-12-08: Supervisor has specified no compulsory submission format.
- 2026-12-08: Pin installed dependency versions by phase.
- 2026-12-08: Keep personal resumes and secrets out of Git. Use synthetic samples for tests.
- 2026-12-08: Parse PDF bytes in memory and preserve page boundaries for later cleaning.
- 2026-12-08: Enforce the requested 5 MB limit as 5 * 1024 * 1024 bytes. Use a configurable 10-page cap.

## Files completed
- .gitignore and PROJECT_STATE.md.
- requirements.txt: installed versions pinned, including FastAPI 0.162.5, Pydantic 2.14.4, Uvicorn 0.54.0, pdfplumber 0.11.10 and pytest 9.2.0.
- app/main.py: typed GET /api/health response.
- app/config.py: PDF size and page limits.
- app/services/pdf_parser.py: in-memory extraction and input errors.
- samples/fake_resume.pdf and samples/sample_job_description.txt: synthetic inputs.
- tests/test_pdf_parser.py: seven parser cases.

## Verified results
- Phase 0 commits: 8df615b and f945a25.
- GET /api/health: HTTP 200, body {"status":"ok"}. GET /docs: HTTP 200.
- pip check: No broken requirements found.
- Fake PDF: 1 page. Sample job description: 215 characters.
- Extracted skills line: Python, SQL, Git, C++, C#, .NET, Node.js
- Parser test run: 7 passed in 0.46s on Windows with Python 3.10.11.
- Cases passed: valid resume, empty file, wrong type, corrupt PDF, oversized file, image-only PDF and page limit.

## Pending verification and open questions
- Extraction approval is pending. Text cleaning, sections and skill matching still need implementation and review.
- API upload validation, fresh-environment installation and deployment have not been tested.
- The scorer, frontend and GitHub upload are pending.
- No open question blocks step 1.4.

## Next 3 actions
1. Step 1.4: implement and test text cleaning, section detection and job-description validation.
2. Step 1.5: add spaCy skill matching, 300+ canonical skills with aliases and matching tests.
3. Step 1.6: display the synthetic sample extraction and wait for "extraction approved".
