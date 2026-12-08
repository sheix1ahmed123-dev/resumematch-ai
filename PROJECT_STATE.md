# ResumeMatch AI - Project State

## Current phase and progress
- Phase 0: 5/5 complete. Phase 1: 6/6 complete.
- Project: 11/30 steps complete, 19 remaining.
- Phase sizes: 5, 6, 6, 5, 5, 3. Next step: Phase 2, step 2.1.
- Last verified: 8 December 2026. Submission deadline: 13 December 2026.

## Working method
- Chat-only guidance in Roman Urdu with simple English.
- Give complete PowerShell commands and file contents. Verify results from pasted output.
- PowerShell 1 runs the server. PowerShell 2 is for setup, tests and Git.
- Report phase and project counts at each step end. Confirm phase boundaries.

## Environment
- Windows 11, CPU only, Python 3.10.11 in .venv.
- Project root: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Git 2.56.1.windows.2, branch main. VS Code 1.149.0.
- Initial check: 211.4 GB disk free, 15.6 GB RAM total, 4.5 GB available.

## Decisions log
- 2026-12-08: Use local commits and upload to a private GitHub repository near the end.
- 2026-12-08: Supervisor has specified no compulsory submission format.
- 2026-12-08: Pin installed dependencies by phase. Keep personal resumes and secrets out of Git.
- 2026-12-08: Parse PDFs in memory. Limit PDFs to 5 MiB and 10 pages.
- 2026-12-08: Preserve original text, clean a separate copy, and keep technical punctuation.
- 2026-12-08: Validate job descriptions at 50 to 10,000 characters with a lightweight English heuristic.
- 2026-12-08: Use canonical skill names with aliases and spaCy PhraseMatcher.
- 2026-12-08: Developer delegated the extraction approval decision. Reviewer approved the displayed synthetic sample output. Extraction gate passed.

## Files completed
- Root: .gitignore, .gitattributes, PROJECT_STATE.md, requirements.txt.
- API and configuration: app/main.py, app/config.py.
- Services: app/services/pdf_parser.py, text_cleaner.py, section_detector.py, job_validator.py and skill_extractor.py.
- Catalog: app/data/skills.json, with 390 canonical skills and 139 aliases.
- Synthetic samples: samples/fake_resume.pdf and samples/sample_job_description.txt.
- Tests: tests/test_pdf_parser.py, test_text_cleaner.py, test_section_detector.py, test_job_validator.py and test_skill_extractor.py.

## Verified results
- Local GET /api/health: HTTP 200, body {"status":"ok"}. GET /docs: HTTP 200.
- spaCy 3.8.18 and en_core_web_sm 3.8.0 loaded locally. pip check passed.
- Full test run: 35 passed in 5.29s. No failures in that run.
- Synthetic extraction review: 1 PDF page, 5 correctly assigned sections, 215-character job description.
- Resume skills: .NET, C#, C++, Git, Node.js, Python, SQL.
- Shared skills: Python, SQL. Job-description-only skills: Data quality, Docker.
- Step 1.4 commit: f412b37. Use git log -1 --oneline to verify the Phase 1 checkpoint commit.

## Pending verification
- Scoring, semantic model startup, suggestions, upload API, frontend and deployment are pending.
- Fresh-environment reinstall, latency and memory measurements are pending.
- Synthetic extraction review is complete. Performance on diverse real resumes is unverified.
- No open question blocks Phase 2. Await developer confirmation to start it.

## Next 3 actions
1. Step 2.1: implement TF-IDF cosine similarity and skill overlap with tests.
2. Step 2.2: explain download size and CPU startup expectations before installing and loading all-MiniLM-L6-v2.
3. Step 2.3: implement configurable full/lightweight scores, section breakdowns and numerical decomposition tests.
