# ResumeMatch AI - Project State

## Current phase
Phase 0 - Local setup and API health check verified on 8 December 2026.
Phase 1 awaits developer confirmation. Submission deadline: 13 December 2026.

## Environment
- Windows 11, CPU-only, Python 3.10.11 inside .venv.
- Project root: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Git 2.56.1.windows.2, branch main. VS Code 1.149.0 x64.
- Initial resource check: 211.4 GB disk free, 15.6 GB total RAM, 4.5 GB available.

## Decisions log
- 2026-12-08: Use the Windows Desktop folder requested by the developer.
- 2026-12-08: Keep meaningful local Git commits. Upload to a private GitHub repository after development, per developer preference.
- 2026-12-08: Ignore .env files, virtual environments and personal resumes. Reserve samples/fake_resume.pdf for synthetic demo data.
- 2026-12-08: Supervisor has specified no compulsory submission format.
- 2026-12-08: Install dependencies by phase. Freeze the versions actually installed in requirements.txt.

## Files completed
- .gitignore: verified rules for .venv, .env, .env.local, personal PDFs and private-resumes/.
- PROJECT_STATE.md: project checkpoint.
- requirements.txt: installed API dependencies pinned, including fastapi==0.162.5, pydantic==2.14.4 and uvicorn==0.54.0.
- app/main.py: FastAPI app with a typed GET /api/health response.
- Local folders created: app/services, app/models, app/data, static/css, static/js, samples, tests, docs and private-resumes.

## Real verification output
- First commit: 8df615b Initialize project state and Git ignore rules
- Dependency check: No broken requirements found.
- Uvicorn: Application startup complete.
- GET /api/health: Health HTTP: 200
- Response: {"status":"ok"}
- GET /docs: Docs HTTP: 200

## Tests and outstanding verification
- Manual HTTP checks passed for /api/health and /docs.
- Automated tests: none written or run yet.
- Fresh-environment reinstall from requirements.txt has not been tested.
- GitHub upload and deployment are pending.
- To verify this checkpoint after saving: git log -2 --oneline and git status --short --branch.

## Open questions
- Awaiting developer confirmation to start Phase 1.

## Next 3 actions
1. After Phase 1 approval, install PDF parsing dependencies and create a clearly fake sample PDF.
2. Implement PDF validation, extraction, text cleaning and section detection, with tests.
3. Display extraction output from synthetic samples and wait for "extraction approved" before building the scorer.
