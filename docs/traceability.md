# Traceability Matrix - Sprint 1

| Req ID | Description | Jira | PR (org repo) | Prompt ver. | Test / evidence |
|---|---|---|---|---|---|
| FR-01 | Natural-language request via CLI | SCRUM-27, SCRUM-28 | #8 | v1.0 | `tests/test_cli.py` (10 tests), screenshots `cli_pass.png` and `cli_fail.png` |
| FR-02 | Generate Verilog-2001 with Gemini using a versioned prompt | SCRUM-23, SCRUM-24, SCRUM-25 | #2, #3, #4 | v1.0 | `tests/test_rtl_gen.py` (8 tests), `tests/test_gemini_client.py` and `tests/test_gemini_client_edge_cases.py` (6 tests), `docs/sprint1/prompt_test_results.md` |
| FR-03 | Compile and simulate with Icarus Verilog | SCRUM-26 | #7 | n/a | `tests/test_harness.py` (5 tests), `pytest_harness.png` |
| NFR-01 | No secrets in the repo | SCRUM-30 | #5 | n/a | `.gitignore`, `.env.example` |
| NFR-02 | PR review gate before merge | SCRUM-30 | #5, #7 | n/a | `branch_protection.png`, "Review required" block on PR #7 |
| NFR-03 | Timeout and bounded retry on LLM calls | SCRUM-13 | #1 | n/a | `tests/test_gemini_client.py` (retry and give-up tests) |
| AI-01 | Prompt versioning and hallucination checks | SCRUM-29 | #5 | v1.0 | `docs/sprint1/hallucination_checklist.md`, `tests/prompt_cases.json`, `tests/run_prompt_cases.py` |
| PM-01 | DoR and DoD, project requirements | SCRUM-22 | #6 | n/a | `docs/team_agreements.md`, `docs/requirements.md` |

All 29 tests pass: `python -m pytest tests -v` on Python 3.13.

# Requirements Traceability Matrix - Sprint 2

IDs are unique within a sprint section. FR-01 to FR-03 appear in Sprint 1 and again in Sprint 2 with a different meaning, so always read an ID together with its sprint. "direct commit" means the change reached main without a merge commit, so its PR number is not in the git history (take it from the GitHub pull request list).

| Requirement ID | Description | Jira Story | Pull Request | Prompt Version | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-01 | Harness failure classification (six kinds) | SCRUM-37 | #13 | N/A | `tests/test_classify_failure.py` (17 tests) |
| FR-02 | Loop controller and repair loop (max 3 repairs) | SCRUM-46 | #11, #16 | N/A | `tests/test_repair_loop.py` (10 tests) |
| FR-03 | Port-invariance guard in the repair agent | SCRUM-44 | #15 | repair v1.0 | `tests/test_repair_agent.py` (19 tests) |
| FR-04 | Testbench generator and validation check | SCRUM-38, SCRUM-39 | #18 | testbench v1.0 | `tests/test_testbench.py` (15 tests), `tests/test_testbench_validation.py` (11 tests) |
| NFR-01 | Offline execution with mocked clients | SCRUM-37, SCRUM-38, SCRUM-43, SCRUM-44, SCRUM-46 | #13, #18, #15, #11 | N/A | whole suite `python -m pytest -q` (137 tests at the end of Sprint 2, `docs/sprint2/retrospective.md`) |
| AIR-01 | Repair prompt constraints (Verilog-2001, no #delay, one code block) | SCRUM-43 | #15 (carried by the SCRUM-44 branch) | repair v1.0 | `tests/test_repair_prompt.py` (12 tests) |
| AIR-02 | Model latency audit and timeout bounds | SCRUM-47 | #17 | N/A | `docs/sprint2/model_audit.md`, `.env.example` |

# Requirements Traceability Matrix - Sprint 3

| Requirement ID | Description | Jira | Pull Request | Prompt Version | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-11 | Pipeline orchestrator: spec, validate, RTL, port contract, testbench, usefulness check, verify/repair, lint, report | SCRUM-49 | #27, #30 | spec_intake, rtl_gen, testbench, repair v1.0 | `tests/test_pipeline.py` (mocked stages) |
| AIR-03 | Testbench usefulness check against a do-nothing stub design | SCRUM-49 | #27, #30 | N/A | `tests/test_pipeline.py` (usefulness tests) |
| NFR-04 | One shared Gemini client per run, per-stage prompt version and elapsed time recorded | SCRUM-49 | #27, #30 | N/A | `tests/test_pipeline.py` (run data tests) |
| FR-12 | Report agent: run report with spec, ports, files, attempts, lint, testbench check, model, prompts, Gemini calls | SCRUM-50 | #33 | report v1.0 | `tests/test_report.py`, `examples/sample_report.md` |
| AIR-04 | Model-written rationale labelled unverified, facts only from run data | SCRUM-50 | #33 | report v1.0 | `tests/test_report.py` (rationale tests) |
| NFR-05 | Report is written even when the model fails | SCRUM-50 | PR #33 | report v1.0 | `tests/test_report.py` (failure tests) |
| FR-13 | Spec intake: plain-English request to a structured specification | SCRUM-48 | #22 | spec_intake v1.0 | `tests/test_spec_intake.py` (7 tests) |
| FR-14 | Spec validation, rendering and port contract | SCRUM-56 | #23 | N/A | `tests/test_spec_schema.py` (12 tests) |
| FR-15 | Spec-driven testbench and usefulness (vacuity) check | SCRUM-52 | direct commit 7bb8084 | testbench v1.1 | `tests/test_testbench_spec.py` (18 tests) |
| FR-16 | Shared lint module, advisory findings | SCRUM-51 | #24, #25 | N/A | `tests/test_lint.py` (42 tests) |
| FR-17 | CLI --pipeline | SCRUM-58 | #29, #31, #32 | N/A | `tests/test_cli_pipeline.py` (4 tests) |
| FR-18 | Golden-set regression through the pipeline | SCRUM-53 | #34 | all agents v1.0 | `tests/test_run_prompt_cases.py` (23 tests), `tests/prompt_cases.json` |
| PM-02 | Architecture document and README describe the current system | SCRUM-59 | direct commit def76b0 | N/A | `docs/architecture.md`, `README.md` |

# Requirements Traceability Matrix - Sprint 4

Same conventions as above. A cell is filled only when it can be checked in the repository.

| Requirement ID | Description | Jira Story | Pull Request | Prompt Version | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-19 | Web UI over run_pipeline with seven result tabs | SCRUM-62 | #41 | N/A | `tests/test_ui.py` (11 tests), `docs/sprint4/screenshots/ui_live_pass.png`, `docs/sprint4/screenshots/pytest_ui.png` |
| FR-20 | Save a run as JSON and replay it offline | SCRUM-62, SCRUM-63 | #41, #42 | N/A | `tests/test_ui.py` (save and replay tests), `examples/demo_runs/` |
| FR-21 | Prompt runner options --cases and --out, cases without ports | SCRUM-63 | #42 | N/A | `tests/test_run_prompt_cases.py` (23 tests), `docs/sprint4/screenshots/wireframe_ui.png` |
| NFR-06 | UI has no pipeline logic; a missing key or a crash is a warning, never a traceback | SCRUM-62 | #41 | N/A | `tests/test_ui.py` |
| NFR-07 | The tests run on every pull request and push to main, with no secret | SCRUM-64 | direct commit c027961 | N/A | `.github/workflows/ci.yaml` |
| AIR-05 | Edge cases are run through the pipeline and the observed behaviour is recorded | SCRUM-65 | direct commit 209f80a | N/A | `tests/edge_cases.json`, `docs/sprint4/edge_case_results.md` (4 of 7 cases recorded tool_missing, so a rerun is pending) |
