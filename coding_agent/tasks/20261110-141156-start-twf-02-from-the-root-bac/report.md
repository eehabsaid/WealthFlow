# Task 20261110-141156-start-twf-02-from-the-root-bac
Goal: Start TWF-02 from the root BACKLOG.md.

Inspect the existing Git-based coding-agent training dataset pipeline.

Determine:
1. How Git commits are discovered and filtered.
2. How training prompts and expected outputs are constructed.
3. How source context and diffs are collected.
4. How tests and protected-file rules are applied.
5. How train/held-out splits are generated.
6. What limitations or gaps exist in the current implementation.

Requirements:
- Inspect actual source files and report evidence with file paths.
- Do not modify application code.
- Do not change the existing training pipeline.
- Do not start dataset extraction or model training.
- Update only BACKLOG.md to mark TWF-02 complete, and only after all acceptance criteria are met.
- Wait for my review before starting TWF-03.

Return a concise report.
Status: COMPLETED

## Work done
- P1 Read pipeline sources + 1 more: done - Read-only inspection of the Git-based coding-agent training pipeline complete; marked TWF-02 complete in BACKLOG.md (only file changed).

Report:
1. Commit discovery/filtering: ai/services/coding/training/history.py — commits() runs `git log --no-merges --reverse` (sha, parent, subject, body); dataset.py candidate() drops commits with no parent (no_parent), no source change, no Django test, >max_s

## Files changed (exact state)
- BACKLOG.md: written

## Verification
Overall: NOT VERIFIED (no automated test ran)
Checks: 2 passed, 0 failed, 8 skipped, 0 not run
Automated tests: pytest (dev_agent) SKIPPED; django tests SKIPPED
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- django check: PASSED
- makemigrations --check: SKIPPED - no matching files changed
- pyflakes: SKIPPED - no matching files changed
- pytest (dev_agent): SKIPPED - no matching files changed
- django tests: SKIPPED - no matching files changed
- eslint: SKIPPED - no matching files changed
- stylelint: SKIPPED - no matching files changed
- htmlhint: SKIPPED - no matching files changed
- prettier: SKIPPED - no matching files changed
- line limit (200): PASSED

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 161080, out 2941

## Agent's own summary (unverified claims)
- Read-only inspection of the Git-based coding-agent training pipeline complete; marked TWF-02 complete in BACKLOG.md (only file changed).

Report:
1. Commit discovery/filtering: ai/services/coding/training/history.py — commits() runs `git log --no-merges --reverse` (sha, parent, subject, body); dataset.py candidate() drops commits with no parent (no_parent), no source change, no Django test, >max_source_files, protected files, bad/too-large diff, or over-long context; build() also drops commits w
