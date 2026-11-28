# Sprint 3 Standup Log

## 25 Nov 2026
**Done:**
- Claimed SCRUM-48 (Spec Intake), SCRUM-56 (Spec Schema), and SCRUM-58 (CLI --pipeline) in Jira.
- Confirmed the interface contract with Shamin: `run_pipeline` will accept a `progress` callback, and prompt versions will be exposed via a `PROMPT_VERSION` module constant.
- Set up local `.venv` for Python 3.13. Baseline `pytest` suite is fully green (24 passed, 5 skipped).
- Created branches for all three stories.
- Discovered that the `port_signature` function mentioned in the plan does not exist yet in `main`; decided to build it as a shared helper in `agents/verifier/` during SCRUM-56.
- Asked PO (Laraib) to confirm if SCRUM-58 should actually be tagged under EPIC-4 on the Jira board.

**Next:**
- Start SCRUM-56 (schema, rendering, port contract) to unblock S3-07 and S3-09.

**Blockers:**
- None.

---

## 27 Nov 2026
**Done:**
- **SCRUM-56 (S3-04):** Completed `spec_schema.py` (validation, rendering, and port contract). Also created the missing `port_signature.py` helper in `agents/verifier/` since it did not exist in the repo. All schema tests green (`test_spec_schema.py`).
- **SCRUM-48 (S3-03):** Completed `extract_spec` agent, `system_prompt.md` v1.0, and error handling. All mocked unit tests green (`test_spec_intake.py`). 
- Attempted real-run evidence for SCRUM-48, but Gemini API returned `InternalServerError` (server-side outage). Documented this for the PO; mocked tests cover the logic.
- **SCRUM-58 (S3-11):** Added `--pipeline` flag to `main.py`, set up exit codes (0/1/2), and mutual exclusion with `--verify`. Created `test_cli_pipeline.py`.

**Next:**
- Push SCRUM-58 branch and open Pull Requests for SCRUM-48 and SCRUM-58 (assigning Areesha for review).
- Run the full `pytest` suite on Day 4 to ensure everything integrates perfectly.

**Blockers / Impediments:**
- **Security Block Resolved:** GitHub Push Protection blocked a push because a real API key was accidentally left in `.env.example`. Fix in progress (amending commit / updating file).
- **Dependency note:** `main.py --pipeline` gracefully handles `ImportError` for Shamin's `agents/pipeline.py`. Once S3-09 is merged, the CLI will automatically use the real orchestrator.

---

## 28 Nov 2026
**Done:**
- Took over SCRUM-49 (Pipeline orchestrator) and SCRUM-50 (Report agent) from the PO, assignees updated in Jira. Dropped the SCRUM-54 draft (handed back to the PO); SCRUM-51 (lint) was already merged (PR #24, #25).
- **SCRUM-49 (S3-09):** Wrote `agents/pipeline.py` with `run_pipeline(request, progress=...)`, matching the interface agreed on 25 Nov (progress callback, `PROMPT_VERSION` constants) and the result keys the `--pipeline` CLI reads (`status`, `stage`, `message`, `report`). Stages: spec, validate, RTL, port contract, testbench, usefulness check, verify/repair, lint, report. Expected failures return a result and never raise; a missing API key or a failed Gemini call returns ERROR.
- Added the testbench usefulness check (run the testbench against a stub design with all outputs tied to 0; if it still passes, the run FAILs as an untrusted testbench), a single shared Gemini client per run, and per-stage prompt version and elapsed time in the result.
- Added `tests/test_pipeline.py` with fake stages (no API key, no Icarus needed). Full `pytest` suite green.
- Read the `--pipeline` branch from SCRUM-58 against the result keys: compatible, but the `run_pipeline` import block is indented outside the `if args.pipeline:` check.

**Next:**
- One real run of the pipeline against Gemini, then open the SCRUM-49 PR (review: Javeria) and add the traceability row.
- Tell Javeria about the indentation issue in her `--pipeline` branch and that it needs `main` merged in.
- SCRUM-50: report agent, `prompts/report/v1.0/`, tests, and a sample report from a real run (after SCRUM-49 is merged).

**Blockers:**
- SCRUM-50 consumes the `run_pipeline` result, so it starts after SCRUM-49 merges. The pipeline handles the report agent being absent until then.