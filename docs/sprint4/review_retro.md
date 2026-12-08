@'
# Sprint 4 Review, Retrospective and Metrics

## 1. Velocity, Sprints 1 to 4
Source: Jira Reports > Velocity chart and Sprint report (fill from Jira, never estimate).

| Sprint | Dates (Jira) | Committed | Completed | % | Scrum Master | Product Owner |
|---|---|---|---|---|---|---|
| 1 | | | | | Laraib | Javeria |
| 2 | | | | | Javeria | Shamin |
| 3 | | | | | Areesha | Laraib |
| 4 | | | | | Shamin | Areesha |

Note on numbering: <one sentence explaining how Jira sprint numbers map to the numbering used in the report>.

## 2. Test counts
| Point in time | Result | Source |
|---|---|---|
| Sprint 3, 27 Nov 2026 | 137 passed | local pytest run |
| Sprint 4 start, 8 Dec 2026, Streamlit not installed in venv | 286 passed, 1 skipped | python -m pytest tests -q |
| Sprint 4 start, 8 Dec 2026, Streamlit installed | <fill in after step 0.1> | python -m pytest tests -q |
| Sprint 4 end | | |

## 3. Evidence index
| Exhibit | Chapter | File or Jira report | Date | Captured by |
|---|---|---|---|---|
| UI wireframe | 3 | docs/sprint4/screenshots/wireframe_ui.png | 2026-12 | Laraib |
| UI live PASS screenshot | 3 | docs/sprint4/screenshots/ui_live_pass.png | 2026-12 | Laraib |
| UI tests screenshot | 4 | docs/sprint4/screenshots/pytest_ui.png | 2026-12 | Laraib |
| Edge-case results | 4 | docs/sprint4/edge_case_results.md | 2026-12 | Javeria |
| CLI repair run | 4 | docs/sprint4/screenshots/cli_repair_run.png | 2026-12 | Areesha |
| Sprint 3 burndown | 5 | docs/sprint3/screenshots/burndown_2026-11-29.png | 2026-11-29 | Areesha |
| Sprint 4 burndown, Day 1 | 5 | docs/sprint4/screenshots/burndown_2026-12-08.png | 2026-12-08 | Shamin |

## 4. Sprint review
<Day 14: what was demonstrated, what was accepted, what was not finished (goes into Future Work)>

## 5. Retrospective (Sprints 1 to 4)
### What went well
### What did not go well
### What we change / lessons learned
'@ | Set-Content -Path docs\sprint4\review_retro.md -Encoding utf8