# Task 20261116-131909-what-does-build-in-ai-services
Goal: What does `build` in `ai/services/coding/edit.py` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
build (lines 88–116) validates a single proposed code change and returns the payload the confirm-card and the later write (apply) need — it writes nothing. Steps: 1) check_path validates the repo-relative path (no absolute paths, no '..', stays inside ROOT, not in blocked/hidden dirs, allowed extension, not protected). 2) Enforces MAX_TEXT (8000 chars) on content/old_str/new_str. 3) If `content` is given and the file doesn't exist → 'add' op: normalizes line endings, checks the file-line limit and syntax (ast for .py, json.loads for .json), returns op/path/content/lines. 4) If the file is missing and no content → error asking to pass `content`. 5) If the file exists, `content` is rejected (must use old_str/new_str); old must be a non-empty string, new a string. 6) Reads the current file, rewrites old/new with the file's existing line endings (_like), and requires old_str to appear exactly once (count==1) to guarantee an unambiguous replacement. 7) Computes `after = current.replace(old, new, 1)`; errors if nothing changes; re-checks the line limit (only if the file grows past max_file_lines) and that the result parses. 8) Returns op='edit' with old_str/new_str (line-ending-normalized), base_sha (sha256 of the current content — the concurrency token apply later compares against), old/new, and a '+X / -Y' lines summary. In short: build is the dry-run/validator that turns a model-proposed change into a checked, confirmable action; apply is what actually writes it.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7012, out 456
