@'
# Sprint 4 Impediment Log

| Date | Blocker | Owner | Resolution |
|---|---|---|---|
| 2026-12-08 | streamlit is not in requirements.txt, so tests/test_ui.py is skipped on a clean install and in CI (286 passed, 1 skipped instead of 297) | Laraib | Open: asked Laraib to add streamlit>=1.35 (S4-03 AC5) |
'@ | Set-Content -Path docs\sprint4\impediment_log.md -Encoding utf8