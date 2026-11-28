# Sprint 3 - Daily Standup Log

## Day 5 - Fri 27 Nov 2026
* **Areesha:** Done: Reviewed Jira and repo status | Next: Start SCRUM-52 testbench code | Blockers: None
* **Javeria:** Done: SCRUM-48 and SCRUM-56 Live | Next: CLI integration | Blockers: None
* **Laraib:** Done: In Review for SCRUM-51 | Next: Pipeline regression | Blockers: None
* **Shamin:** Done: Pipeline and report progress | Next: Orchestrator integration | Blockers: None
* **Burndown:** screenshots/burndown_2026-11-27.png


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