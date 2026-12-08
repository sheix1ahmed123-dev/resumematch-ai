# ResumeMatch AI - Project State

## Current phase
Phase 0 - Local setup. Submission deadline: 13 December 2026.

## Verified environment
- Windows 11, CPU-only. Project is on the OneDrive Desktop.
- Python 3.10.11 runs from the project .venv. Inside venv: True.
- Git 2.56.1.windows.2. Repository initialized on main.
- VS Code 1.149.0 x64.
- At the initial check: 211.4 GB disk free, 15.6 GB RAM total, 4.5 GB RAM available.

## Decisions log
- 2026-12-08: Use the Desktop folder selected by the developer.
- 2026-12-08: Keep local commits during development. Upload to a private GitHub repo after development.
- 2026-12-08: Ignore secrets, the virtual environment and personal resumes. Reserve samples/fake_resume.pdf for the synthetic demo.
- 2026-12-08: Supervisor has specified no compulsory submission format.

## Files and folders verified
- Root files: .gitignore and PROJECT_STATE.md.
- Local folders: app/services, app/models, app/data, static/css, static/js, samples, tests, docs, private-resumes.
- PowerShell confirmed ignore rules matched .venv/Scripts/python.exe, .env, .env.local, private-resumes/example.docx and personal_resume.pdf.
- Before staging, Git reported only .gitignore and PROJECT_STATE.md as untracked.

## Tests and pending verification
- No application tests run yet. No application code written yet.
- First commit awaits verification with git log and git status.
- Dependencies, health endpoint, deployment and GitHub upload are pending.

## Open questions
- None blocking Phase 0.

## Next 3 actions
1. Verify the first local commit and its file list.
2. Create requirements.txt and install the pinned API dependencies into .venv.
3. Implement GET /api/health and verify the HTTP response locally.
