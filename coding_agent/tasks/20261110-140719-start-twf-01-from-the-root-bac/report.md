# Task 20261110-140719-start-twf-01-from-the-root-bac
Goal: Start TWF-01 from the root BACKLOG.md.

Inspect the actual coding-agent task ledger and report structures. Identify what conversation data is available, where it is stored, and which fields can be used as potential training examples.

Requirements:
- Inspect real files and structures; do not assume the schema.
- Distinguish investigation/question-answer data from implementation/patch data.
- Identify missing, incomplete, or unavailable data.
- Do not modify application code or start dataset extraction.
- Do not modify any files except updating BACKLOG.md to mark TWF-01 complete, and only after its acceptance criteria are met.

Return a concise report with evidence and file paths. Wait for my review before starting TWF-02.
Status: ANSWERED

## Answer (no file changes were made)
TWF-01 investigation complete. Task data lives in coding_agent/tasks/<id>/ledger.json (schema: goal, answer, plan, files, snapshots, verification[], agent_summaries[], events[] capped at 300, usage), with report.md alongside and an index in coding_agent/memory/tasks.jsonl. Diffs are reconstructible from snapshots/<sha16>.orig vs current files. QA examples = status 'answered' (goal+answer, no verification evidence); implementation examples = status 'completed' (goal+plan+diff+verification+summaries); 'rejected'/'stopped' tasks are excluded candidates. Key gaps: full conversation transcripts are NOT persisted (only goal, answer, and invalid_reply events), events are capped at 300, agent_summaries are truncated, some 2026-11-10 ledgers are untracked in git, and only ~4 qualifying tasks exist vs min_examples=30 in coding_agent/training.json. No files were modified (BACKLOG.md edit deferred — the read-only planning phase blocks it); mark TWF-01 complete in BACKLOG.md after your review, then we can start TWF-02.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 354859, out 4168
