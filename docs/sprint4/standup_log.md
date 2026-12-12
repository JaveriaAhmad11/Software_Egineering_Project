# Sprint 4 Standup Log

Each entry is committed the same day. A burndown screenshot is saved in docs/sprint4/screenshots/ at each standup.

Sprint 4 ran from 3 Dec to 11 Dec 2026. This log was started on Day 6 (8 Dec); standups for Days 1 to 5 were not logged.

## 2026-12-08 (Day 6)
- Done: pulled all merged work from main (UI, CI workflow, edge-case pack, demo script, Chapter 3 draft); ran the test suite (286 passed, 1 skipped before Streamlit was installed in the venv); created the Sprint 4 tracking files.
- Today: Sprint 4 planning notes, impediment log and review/retro file; first burndown screenshot.
- Blockers: Streamlit missing from requirements.txt, so the UI tests are skipped in a clean environment (see impediment_log.md).
- Points burned so far: <from the Jira burndown chart> / 40


## 2026-12-09 (Day 7)
- Done: Sprint 4 tracking files committed and pushed (SCRUM-61 branch); synced main; Streamlit installed in venv, tests now 297 passed; read Javeria's edge-case results and found that 4 of 7 cases stopped with tool_missing (iverilog not found), so they did not test the pipeline.
- Today: open the SCRUM-61 PR; rerun the edge cases that failed with tool_missing; start SCRUM-67.
- Blockers: streamlit missing from requirements.txt (Laraib); edge-case results need a rerun (Javeria).
- Points burned so far: <from today's Jira burndown chart> / 40

## 2026-12-10 (Day 8)
- Done: spec checks (no output port, reserved words) with 10 tests; golden set rerun (5 of 8 pass, then 3 of 3 on a rerun of the failures, PC-05 with 1 repair); known limitations KL-1 to KL-6; SCRUM-67 PR opened.
- Today: SCRUM-67 review by Javeria; collect Sprint 1 to 4 data from Jira for Chapter 5.
- Blockers: streamlit missing from requirements.txt (Laraib); edge-case rerun on main (Javeria).
- Points burned so far: <from today's Jira burndown chart> / 40


## 2026-12-11 (Day 9)
- Done: SCRUM-67 spec checks and known limitations; golden-set rerun; retro table corrected with the real sprint dates.
- Today: Chapter 5 (SCRUM-71); the SCRUM-61 closing steps happen when the sprint ends.
- Blockers: streamlit missing from requirements.txt (Laraib)
- Points burned so far: (fill from the Jira burndown) / 40


## 2026-12-12 (Day 10)
- Done: Chapter 5 draft committed; sprint-close message sent to the team.
- Today: collect the team’s final card status; complete the sprint in Jira; final velocity and retro.
- Blockers: teammates still finishing their cards.
- Points burned so far: <28> / 40
