# Task 20261110-142415-start-twf-03-from-the-root-bac
Goal: Start TWF-03 from the root BACKLOG.md.

Design a proposed dataset schema for training examples extracted from real coding-agent task ledgers.

Requirements:

1. Inspect the actual ledger and report structures identified in TWF-01.
2. Define separate example types for:
   - Investigation / question-answer tasks.
   - Implementation / patch tasks.
3. Identify the source fields required for each example.
4. Define how task status, verification results, approval state, and completeness affect eligibility.
5. Define metadata needed for traceability, deduplication, and deterministic train/held-out splitting.
6. Address missing transcripts, truncated summaries, incomplete tasks, and unavailable snapshots.
7. Ensure the proposed format remains compatible with the existing Git-based dataset pipeline without mixing incompatible training objectives.

Constraints:
- This is a design and inspection task only.
- Do not implement the schema.
- Do not modify application code or training files.
- Do not extract or generate datasets.
- Do not start model training.
- Update only BACKLOG.md to mark TWF-03 complete, and only after all acceptance criteria are met.
- Return the proposed schema with concrete JSON examples for both example types, explain the design decisions, and identify unresolved questions.
- Wait for my review before starting TWF-04.
Status: STOPPED - P1: the model gave 3 replies in a row that were not valid protocol JSON (no usable JSON object; the reply began: {"tool": "edit_files", "args": {"edits": [{"path": "BACKLOG.md", "replacements": [{"old": "### TWF-04 - Confirm compatib)

## Work done
- P1 Document the TWF-03 schema design in BACKLOG.md and set its status to complete: stopped

## Files changed (exact state)
- BACKLOG.md: written

## Verification
Overall: NOT VERIFIED - the final checks did not run (the task did not finish).

## Not run / open issues
- Stopped: P1: the model gave 3 replies in a row that were not valid protocol JSON (no usable JSON object; the reply began: {"tool": "edit_files", "args": {"edits": [{"path": "BACKLOG.md", "replacements": [{"old": "### TWF-04 - Confirm compatib)
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 329213, out 13056
