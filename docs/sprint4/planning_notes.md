@'
# Sprint 4 Planning Notes

| Item | Value |
|---|---|
| Sprint | 4 of 4 (final) |
| Dates | <start date from Jira> to <end date from Jira> |
| Committed | 40 story points (10 per member), checked against Sprint 3 velocity of <points completed in Sprint 3, from Jira Velocity report> |
| Scrum Master | Shamin Bibi |
| Product Owner | Areesha Naeem |
| Developers | Laraib Samreen, Javeria Ahmad |

## Sprint goal
A user opens one web page, types a hardware request and sees the whole pipeline result: specification, design, testbench with its usefulness check, verification and repair history, lint findings, report and run information. A recorded run can be replayed without network or API quota. The test suite runs in CI. Edge cases and the golden set are recorded, and the Final Project Report documents Sprints 1 to 4 with evidence from the repository and Jira.

## Committed stories
| Jira | Story | Pts | Owner |
|---|---|---|---|
| SCRUM-60 | Backlog refinement, acceptance, final acceptance review | 2 | Areesha |
| SCRUM-61 | Sprint tracking and four-sprint metrics | 3 | Shamin |
| SCRUM-62 | Web UI over run_pipeline | 5 | Laraib |
| SCRUM-63 | UI tests, offline replay, wireframe, runner --cases and --out | 2 | Laraib |
| SCRUM-64 | CI workflow | 2 | Javeria |
| SCRUM-65 | Edge-case pack and live run | 3 | Javeria |
| SCRUM-66 | Demo script, recorded runs, dry runs | 3 | Areesha |
| SCRUM-67 | Pipeline stabilization from live findings | 2 | Shamin |
| SCRUM-68 | Report: Project Overview and Requirements | 3 | Areesha |
| SCRUM-69 | Report: Architecture, Design and Implementation | 5 | Javeria |
| SCRUM-70 | Report: Testing evidence | 3 | Laraib |
| SCRUM-71 | Report: Agile Project Management, Sprints 1 to 4 | 5 | Shamin |
| SCRUM-72 | Report assembly: cover, conclusion, lessons, future work, references, final PDF | 2 | Areesha |
| | **Total** | **40** | |

## Cut order if behind (Product Owner decides)
1. Detail beyond the required tables in the Agile Management chapter (SCRUM-71)
2. Edge-case pack reduced to four cases (SCRUM-65)
3. CI workflow (SCRUM-64)

The UI (SCRUM-62, SCRUM-63), the report chapters and the demo script are never cut.

## Working agreements
- Standup every day, logged the same day in standup_log.md, with a burndown screenshot.
- Branches are feature/SCRUM-xx-short-name; commits and PR titles start with the Jira ID; one story per PR.
- Cross-review ring: Laraib's PRs by Areesha, Areesha's by Shamin, Shamin's by Javeria, Javeria's by Laraib, within 24 hours.
- Feature freeze: all code PRs merged before the freeze; after that only bug-fix PRs and report work.
- Own API key in a local .env; keys never in commits or screenshots.
'@ | Set-Content -Path docs\sprint4\planning_notes.md -Encoding utf8