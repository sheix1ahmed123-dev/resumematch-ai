# ResumeMatch AI - Project State

## Current phase
- Phase 0: 5/5 complete. Phase 1: 4/6 complete. Project: 9/30 complete, 21 remaining.
- Last verified on 8 December 2026. Submission deadline: 13 December 2026.
- Next step: 1.5A, install spaCy and verify the English model.

## Working method
- Chat-only, Roman Urdu with simple English. Give complete commands and file contents.
- PowerShell 1 runs the server. PowerShell 2 is for setup, tests and Git.
- Verify pasted output before marking steps complete. Report phase and project counts.
- Stop for "extraction approved" before building the scorer.

## Environment
- Windows 11, CPU only, Python 3.10.11 in .venv, Git 2.56.1.windows.2, VS Code 1.149.0.
- Project: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Initial resources: 211.4 GB disk free, 15.6 GB RAM total, 4.5 GB available.

## Decisions log
- 2026-12-08: Use the Desktop project folder, local commits and private GitHub upload near the end.
- 2026-12-08: Supervisor has no compulsory submission format.
- 2026-12-08: Pin dependencies by phase. Use synthetic samples and keep secrets and personal resumes out of Git.
- 2026-12-08: Parse PDFs in memory with 5 MiB and 10-page limits. Preserve original text and page boundaries.
- 2026-12-08: Keep technical punctuation for skill matching. Use a lightweight English heuristic for job descriptions.

## Completed files
- Root: .gitignore, .gitattributes, PROJECT_STATE.md, requirements.txt.
- API and config: app/main.py, app/config.py.
- Services: pdf_parser.py, text_cleaner.py, section_detector.py, job_validator.py in app/services/.
- Samples: samples/fake_resume.pdf and samples/sample_job_description.txt.
- Tests: test_pdf_parser.py, test_text_cleaner.py, test_section_detector.py, test_job_validator.py in tests/.

## Verified results
- Local GET /api/health returned HTTP 200 and {"status":"ok"}. GET /docs returned HTTP 200.
- Synthetic PDF: 1 page. Job description: 215 characters.
- Fake resume skills line preserved C++, C#, .NET and Node.js. All five sections detected.
- Step 1.4 test run: 28 passed in 0.80s. No failures.
- Job-description length tests passed at 49, 50, 10000 and 10001 characters.
- Previous commits include 8df615b, f945a25, f859fc1 and 318c1f7.

## Pending verification
- spaCy setup, skill extraction, extraction approval, scoring and API upload workflow are pending.
- Fresh installation, frontend, private GitHub upload and deployment are pending.
- No open question blocks Step 1.5.

## Next 3 actions
1. Install spaCy and verify en_core_web_sm in the project environment.
2. Build the 300+ skill catalog and alias matcher, then test punctuation, plurals and multi-word skills.
3. Review synthetic extraction output and wait for "extraction approved".
