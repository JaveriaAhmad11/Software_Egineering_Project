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

| Requirement ID | Description | Jira Story | Pull Request | Prompt Version | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-01 | Harness failure classification | S2-05[cite: 7] | PR #[X] | N/A | `tests/test_harness.py` |
| FR-02 | Loop controller (max 3 repairs) | S2-11[cite: 7] | PR #[X] | N/A | `tests/test_repair_loop.py`[cite: 12] |
| AIR-01 | Repair prompt v1.0 constraints | S2-08[cite: 7] | PR #[X] | v1.0[cite: 9] | `tests/test_repair.py`[cite: 12] |
| **FR-01** | Harness failure classification (6 categories) | SCRUM-37 | PR # [Link] | N/A | `tests/test_harness.py` (17 tests) |
| **FR-02** | Loop controller & repair loop (max 3 retries) | SCRUM-46 / S2-11 | PR # [Link] | N/A | `tests/test_repair_loop.py` |
| **FR-03** | Port-invariance guard (interface protection) | SCRUM-44 | PR # [Link] | N/A | Unit tests (19 tests) |
| **FR-04** | Testbench generator & validation check | SCRUM-38 / SCRUM-39 | PR # [Link] | v1.0 | `tests/test_testbench_gen.py` (26 tests) |
| **NFR-01** | Offline execution with mocked clients | SCRUM-43 / SCRUM-38 | PR # [Link] | N/A | Project-wide unit test suite (137 tests) |
| **AIR-01** | Repair prompt configuration & constraints | SCRUM-43 | PR # [Link] | v1.0 | `tests/test_repair.py` |
| **AIR-02** | Model latency audit & timeout bounds | SCRUM-47 / S2-12 | PR # [Link] | N/A | `.env.example` / Live audit logs |


# Requirements Traceability Matrix - Sprint 3

| Requirement ID | Description | Jira | Pull Request | Prompt Version | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FR-11 | Pipeline orchestrator: spec, validate, RTL, port contract, testbench, usefulness check, verify/repair, lint, report | SCRUM-49 | PR #<number> | spec_intake, rtl_gen, testbench, repair v1.0 | `tests/test_pipeline.py` (mocked stages) |
| AIR-03 | Testbench usefulness check against a do-nothing stub design | SCRUM-49 | PR #<number> | N/A | `tests/test_pipeline.py` (usefulness tests) |
| NFR-04 | One shared Gemini client per run, per-stage prompt version and elapsed time recorded | SCRUM-49 | PR #<number> | N/A | `tests/test_pipeline.py` (run data tests) |
| FR-12 | Report agent: run report with spec, ports, files, attempts, lint, testbench check, model, prompts, Gemini calls | SCRUM-50 | PR #<number> | report v1.0 | `tests/test_report.py`, `examples/sample_report.md` |
| AIR-04 | Model-written rationale labelled unverified, facts only from run data | SCRUM-50 | PR #<number> | report v1.0 | `tests/test_report.py` (rationale tests) |
| NFR-05 | Report is written even when the model fails | SCRUM-50 | PR #33 | report v1.0 | `tests/test_report.py` (failure tests) |