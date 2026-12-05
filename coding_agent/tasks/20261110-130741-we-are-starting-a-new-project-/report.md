# Task 20261110-130741-we-are-starting-a-new-project-
Goal: We are starting a new project: **Train WealthFlow Coding Agent using real agent experiences**.

First, inspect the existing project backlog/task-tracking mechanism and the existing coding-agent training implementation.

**Your task in this execution is ONLY to add the complete implementation plan to the existing backlog. Do not implement any code yet.**

Create separate, trackable backlog items with clear acceptance criteria for these phases:

**Phase 1 — Audit and design**
1. Inspect actual task ledger/report structures and identify available conversation data.
2. Identify which task statuses and event types qualify as training examples.
3. Design separate formats for:
   - Investigation/question-answer examples.
   - Code implementation/patch examples.
4. Confirm compatibility with the current Agent2 training format and avoid mixing incompatible examples.

**Phase 2 — Dataset extraction**
5. Build an extractor for completed coding-agent task ledgers.
6. Extract user requests, agent answers, implementation diffs, and verification evidence where applicable.
7. Exclude incomplete, failed, rejected, and unverified tasks.
8. Exclude secrets and sensitive personal/financial information.
9. Deduplicate examples and validate their structure.

**Phase 3 — Review and curation**
10. Generate a reviewable dataset and report.
11. Allow manual approval or rejection of individual examples.
12. Preserve source task IDs for traceability.
13. Ensure rejected examples never enter training datasets.

**Phase 4 — Dataset preparation**
14. Create separate datasets for investigation and implementation.
15. Create deterministic training/held-out splits to prevent data leakage.
16. Add dataset quality checks and statistics.
17. Preserve the existing Git-based patch dataset pipeline unchanged.

**Phase 5 — Testing**
18. Add automated tests for extraction, filtering, privacy, deduplication, approval, and splitting.
19. Run a dry-run against available real task history.
20. Review sample outputs and correct any quality issues.

**Phase 6 — Training integration**
21. Integrate approved datasets into the appropriate training workflow.
22. Keep training configuration separate for each example type.
23. Ensure the existing Agent2 training/export workflow remains functional.
24. Document the complete workflow.

**Rules:**
- Do not modify the existing training pipeline during this backlog-only task.
- Do not start model training.
- Do not create a new parallel backlog if the project already has one.
- Follow project file-size and architecture conventions.
- Every item must be independently trackable and have clear completion criteria.
- Mark all new items as pending.
- Report the backlog location and list the created item IDs.
Status: STOPPED - P1: the model gave 3 replies in a row that were not valid protocol JSON (no usable JSON object; the reply began: {"tool": "edit_files", "args": {"edits": [{"path": "BACKLOG.md", "content": "# WealthFlow Coding-Agent Training Backlog\)

## Work done
- P1 Confirm no existing backlog and ledger/training context (done via git ls-files, grep, reads of coding_agent/README.md, training.json, memory/tasks.jsonl) + 1 more: stopped

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).

## Not run / open issues
- Stopped: P1: the model gave 3 replies in a row that were not valid protocol JSON (no usable JSON object; the reply began: {"tool": "edit_files", "args": {"edits": [{"path": "BACKLOG.md", "content": "# WealthFlow Coding-Agent Training Backlog\)
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 681316, out 13902
