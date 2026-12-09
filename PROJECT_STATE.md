# ResumeMatch AI - Project State

## Current phase
- Date: 9 December 2026. Submission deadline: 13 December 2026.
- Phase 0: 5/5. Phase 1: 6/6. Phase 2: 6/6. Phase 3: 4/5.
- Phase 4: 5/5. Phase 5: 3/3 once this checkpoint push is verified.
- After push verification: 29/30 complete. The remaining step is 3.5.
- CV bullet, LinkedIn description and submission links delivered in chat.
- Actual submission to a supervisor: not confirmed. No compulsory format was specified.

## Working method
- Chat-only guidance in Roman Urdu with simple English.
- PowerShell 1 runs Uvicorn. PowerShell 2 handles Git, setup and verification.
- Give complete commands. Verify results from pasted output.
- Report phase and project counts after each step.

## Environment
- Windows 11, Intel Core i5 12th generation, CPU only.
- Python 3.10.11, Git 2.56.1.windows.2, VS Code 1.149.0.
- Project: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Local full-model cache: .venv/model-cache.

## Decisions log
- 8 Dec 2026: Process uploaded PDFs in memory. Keep personal resumes and secrets outside Git.
- 8 Dec 2026: Limit PDFs to 5 MiB and 10 pages. Accept job descriptions of 50 to 10,000 characters.
- 8 Dec 2026: Full weights are 40% TF-IDF, 40% semantic and 20% skill overlap. Lightweight uses TF-IDF and skill overlap in a 2:1 ratio.
- 8 Dec 2026: Developer delegated the synthetic extraction review. Extraction approved.
- 8 Dec 2026: Final keyboard and narrow-screen checks deferred at developer request.
- 9 Dec 2026: Developer chose a public open-source GitHub repo with an MIT license.
- 9 Dec 2026: Render requested card verification. Deployed on Railway in lightweight mode without adding a card.
- 9 Dec 2026: Developer requested a visual redesign after Phase 5. Styling preferences are still open.

## Completed deliverables
- FastAPI health, readiness and multipart analysis endpoints.
- PDF parsing, cleaning, section detection, 390 canonical skills and 139 aliases.
- Full and lightweight scoring, numerical score decomposition and suggestions.
- Upload form, drag-and-drop, dashboard, charts, dark mode and printable PDF report.
- Synthetic fixtures and automated regression, sanity, API and upload privacy tests.
- README, Dockerfile, render.yaml, LICENSE, saved OpenAPI schema and model notes.
- Benchmark JSON, two README screenshots and two-frame demo GIF.

## Verified acceptance evidence
- Fresh Windows virtual environment: 95 passed, 1 warning in 60.31s. Full-model tests reused the downloaded model cache.
- Warning: FastAPI telemetry dependency deprecation.
- Invalid upload checks: wrong type, too large, image-only and invalid job description passed.
- Local privacy checks: tested responses and captured logs omitted synthetic private markers. Tested upload spool stayed in memory.
- Sample score: 39.12 lightweight and 49.00 full. Displayed points reproduced the final scores.
- Live multipart upload: HTTP 200, 39.12 lightweight, Python and SQL matched.
- Public homepage, /docs, /api/health and /api/ready: HTTP 200.
- Local lightweight benchmark: 20 sequential synthetic uploads, p50 76.82 ms, p95 85.24 ms. Server working set: 351.86 MiB after warm-up and 359.31 MiB after the final upload.
- README live link, screenshots and GIF references verified.
- GitHub API confirmed public visibility, main branch, description, MIT license and all five requested topics.
- Honest limitations are documented. Real hiring-outcome validation has not been performed.

## Submission links
- Live: https://resumematch-ai-production-2bf211d4.up.railway.app/
- API docs: https://resumematch-ai-production-2bf211d4.up.railway.app/docs
- Repository: https://github.com/sheix1ahmed123-dev/resumematch-ai

## Open items and next 3 actions
1. Verify this checkpoint commit reached origin/main.
2. Complete deferred step 3.5: keyboard file chooser, keyboard print and final 375 px layout review. Keyboard activation of Analyze was already verified.
3. Agree on the new styling and colors, then update the live frontend and recheck the dashboard and print report.

## Verification limits
- Fresh installation was tested before the final README was published. A verbatim walkthrough of the published README on a new machine remains untested.
- Hosted peak memory, concurrent load and provider-level log retention remain unverified.
- Railway demo availability depends on the hosting allowance.
