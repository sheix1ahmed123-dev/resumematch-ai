# ResumeMatch AI - Project State

## Progress
- Verified on 8 December 2026. Deadline: 13 December 2026.
- Phase 0: 5/5. Phase 1: 6/6. Phase 2: 6/6.
- Project: 17/30 steps complete, 13 remaining.
- Next: Phase 3, step 3.1, after developer confirmation.

## Working method
- Chat-only. Give complete commands and file contents in Roman Urdu with simple English.
- PowerShell 1 runs Uvicorn. PowerShell 2 runs setup, tests and Git.
- Verify pasted results. Report step number and remaining phase/project counts.
- Confirm phase boundaries. Extraction approval was delegated and granted in Phase 1.

## Environment
- Windows 11, CPU only. Python 3.10.11 in .venv. Git 2.56.1.windows.2. VS Code 1.149.0.
- Project root: C:\Users\hp\OneDrive\Desktop\resumematch-ai
- Initial check: 211.4 GB disk free, 15.6 GB RAM total, 4.5 GB available.
- Local model cache: .venv/model-cache. Full mode needs the cached model.
- Runtime flag: RESUMEMATCH_MODE=full or lightweight. Default is full.

## Decisions log
- 2026-12-08: Keep local commits and upload to private GitHub near the end. Supervisor has no compulsory submission format.
- 2026-12-08: Keep secrets and personal resumes out of Git. Use synthetic fixtures.
- 2026-12-08: Process uploads in memory. PDF cap is 5 MiB and 10 pages. Job text length is 50 to 10,000 characters.
- 2026-12-08: Use 390 canonical skills and 139 aliases with spaCy PhraseMatcher.
- 2026-12-08: Full weights are 40% TF-IDF, 40% semantic, 20% skills. Lightweight keeps the 40:20 ratio.
- 2026-12-08: Unavailable components receive no weight. A computed zero retains its weight. Displayed component points sum to the final score.
- 2026-12-08: Load models once per server process. Lightweight skips the semantic model.
- 2026-12-08: The score measures heuristic similarity. It has not been validated against recruiter decisions.

## Completed files and features
- Root: requirements.txt, .gitignore, .gitattributes and PROJECT_STATE.md.
- API: app/main.py, app/config.py, app/analyze_route.py and app/models/schemas.py.
- Services: PDF parsing, text cleaning, section detection, job validation, skill extraction, scoring, score breakdown, match analysis, suggestions and analysis orchestration.
- Data: app/data/skills.json, samples/fake_resume.pdf and samples/sample_job_description.txt.
- Endpoints: GET /api/health, GET /api/ready, POST /api/analyze and generated /docs.
- Tests include parser, cleaner, sections, job validation, skills, scoring, suggestions, API, privacy and tests/test_scoring_sanity.py.
- Verified API checkpoint commit: f4a6999.

## Verified results
- Fake sample: Python and SQL matched. Docker and Data quality detected only in the job. Education score unavailable because the job specified no degree.
- Sample score: lightweight 39.12; full 49.00. Both breakdowns reproduced their scores.
- Startup observed in one lifespan check: lightweight 1.21s; full 16.26s. First model load including download was 32.87s.
- Local upload tests covered success, wrong content, image-only PDF, empty job, size limits, safe errors, captured logs and in-memory spooling on the tested fixture.
- Sanity set: 9 role pairs, 1 skills-removed variant and 3 invalid pairs.
- Lightweight good/partial/unrelated: Python 52.28/17.99/3.48; data 61.91/18.27/5.80; frontend 58.14/17.02/3.35.
- Full good/partial/unrelated: Python 62.62/26.14/3.09; data 67.35/28.83/7.08; frontend 68.18/25.99/5.20.
- Removing FastAPI and PostgreSQL: lightweight 52.28 to 22.79; full 62.62 to 39.25.
- Sanity run: 11 passed in 24.92s. Full suite with RUN_FULL_MODEL_TESTS=1: 95 passed, 1 warning in 30.21s.
- Warning: FastAPI dependency uses a deprecated OpenTelemetry import. No failed tests in that run.

## Pending and unverified
- Frontend, browser end-to-end checks, report printing, screenshots and demo GIF.
- Fresh Windows reinstall, Docker build, hosting memory fit and deployment logs.
- Endpoint latency p50/p95 and memory on approximately 20 requests.
- README, model notes, saved OpenAPI JSON, private GitHub upload and live deployment.
- No open technical question blocks Phase 3. Await developer confirmation.

## Next 3 actions
1. Step 3.1: build and serve the responsive upload form with accessible labels, PDF preview and job-description counter.
2. Step 3.2: connect the form to POST /api/analyze with loading, disabled-submit and inline errors.
3. Step 3.3: render score components, chart, matched/missing skills and prioritized suggestions.

## Phase 4 handoff
This update supersedes the earlier progress and next-actions sections.
- Phase 3 steps 3.1 to 3.4 verified. Upload, API integration, dashboard, theme and print report work in the tested browser.
- Fake sample in lightweight mode: 39.12/100. Editing the job hides stale results.
- Step 3.5 DEFERRED by developer request until all other phases are finished.
- Already checked: 375 px browser view selected; keyboard activated Analyze and showed the expected short-job error.
- Still pending: keyboard file selection, keyboard print, and final narrow-screen layout check.
- Progress: 21/30 complete; 9 remaining, including the deferred step.
- Current phase: Phase 4. Deadline: 13 December 2026.
- Decision: use a lightweight Docker image for the initial Render deployment.
- Last full pytest result: 95 passed, 1 warning. Docker build and live deployment are unverified.
- Next 3 actions: prepare deployment files, verify a container build and HTTP response, then run fresh-environment and regression checks.

## Verified Railway deployment - 9 December 2026

- This checkpoint supersedes earlier deployment-pending entries.
- Phase 4: 5/5 complete. Project: 26/30 complete, 4 remaining.
- The developer selected a public, open-source GitHub repository. MIT license presence still needs verification.
- Render requested card verification. The developer chose to continue without a card and deployed to Railway.
- Live URL: https://resumematch-ai-production-2bf211d4.up.railway.app/
- Live readiness: lightweight, ready=true, skills_loaded=true, semantic_loaded=false.
- Live upload: HTTP 200, score 39.12. Matched: Python, SQL. Missing: Data quality, Docker.
- Fresh Windows install with cached model: 95 passed, 1 warning in 60.31 seconds.
- Local benchmark: 20 verified uploads, p50 76.82 ms, p95 85.24 ms in lightweight mode.
- Documentation: README, OpenAPI schema, model notes, benchmark, screenshots and demo GIF completed.
- Outstanding: Phase 5 acceptance review, fixes/rechecks and portfolio polish. Step 3.5 remains deferred.
- Next three actions: verify the README push, run the final acceptance review, then resolve outstanding checks.
