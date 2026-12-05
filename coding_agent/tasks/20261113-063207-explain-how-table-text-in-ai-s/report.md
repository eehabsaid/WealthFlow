# Task 20261113-063207-explain-how-table-text-in-ai-s
Goal: Explain how _table_text in ai/services/attachments/extract.py turns spreadsheet rows into text for the AI.
Status: COMPLETED

## Work done
- P1 Read extract.py + 1 more: done - Explanation (no changes made): _table_text (extract.py:41-58) takes `sheets` (dict of sheet name -> list of rows, capped at SHEET_ROWS=2000 read rows) and `total_rows` (true row counts). Per sheet it: (1) treats rows[0] as the header, strips/casts cells to str, and emits a markdown heading `## {name}: {total_rows-1} data rows, columns: ...` (empty sheets skipped); (2) for each header column, parse

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6285, out 575

## Agent's own summary (unverified claims)
- Explanation (no changes made): _table_text (extract.py:41-58) takes `sheets` (dict of sheet name -> list of rows, capped at SHEET_ROWS=2000 read rows) and `total_rows` (true row counts). Per sheet it: (1) treats rows[0] as the header, strips/casts cells to str, and emits a markdown heading `## {name}: {total_rows-1} data rows, columns: ...` (empty sheets skipped); (2) for each header column, parses the body cells with _num() (Decimal, tolerates commas, rejects non-numerics) and, if at least half
