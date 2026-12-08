# Sprint 4 - Daily Standup Log

## 3 Dec (Day 1) — Javeria
**Done:**
- Claimed Sprint 4 tickets: S4-05 (CI Workflow), S4-06 (Edge Cases), and S4-10 (Report Chapter 3).
- Created `.github/workflows/ci.yml` to run automated tests on every push and PR.
- Opened PR for CI workflow and moved S4-05 to "In Review".

**Next:**
- Wait for CI to run on GitHub and capture the green checkmark for evidence.
- Start reviewing the edge case pack for S4-06.

**Blockers:**
- None.

---

## 4 Dec (Day 2) — Javeria
**Done:**
- CI workflow passed successfully on GitHub (green check). Screenshot captured for S4-05.
- Created `tests/edge_cases.json` with 7 specific cases (extreme widths, prompt injection, empty prompts, etc.).

**Next:**
- Create a temporary runner script to execute the edge cases live through the pipeline.

**Blockers:**
- Laraib's `run_prompt_cases.py` (S4-04) does not yet support `--cases` or `--out` flags. 
- **Resolution:** Built a temporary runner script (`tests/run_edge_cases.py`) to unblock my own testing without touching Laraib's code.

---

## 5 Dec (Day 3) — Javeria
**Done:**
- Ran all 7 edge cases live through the pipeline using the temporary script.
- Analyzed the results: no Python crashes, endless loops, or prompt leaks. The system correctly failed the invalid/injection cases.
- Wrote the owner analysis in `docs/sprint4/edge_case_results.md` and opened PR for S4-06.

**Next:**
- Start drafting Chapter 3 (Architecture, Design & Implementation) for S4-10.

**Blockers:**
- None.

---

## 6 Dec (Day 4) — Javeria
**Done:**
- Completed the skeleton and full text for Report Chapter 3 (S4-10).
- Wrote out the system architecture, agent tool-use and guardrails, repair-loop sequence, data contracts, prompt registry, and AI constraints mapping.

**Next:**
- Add final visuals (diagrams, wireframe) to Chapter 3 and submit for review.

**Blockers:**
- None.

---

## 8 Dec (Day 5) — Javeria
**Done:**
- Finalized Chapter 3 of the report (S4-10) with all diagrams, tables, and UI wireframes included.
- Submitted the report document and uploaded final evidence to Jira for S4-05, S4-06, and S4-10. 
- Completed all assigned Sprint 4 coding and documentation tasks.

**Next:**
- Assist Shamin with any last-minute pipeline stabilization (S4-08).
- Prepare for the viva by reviewing the CI workflow and edge-case findings.

**Blockers:**
- None.