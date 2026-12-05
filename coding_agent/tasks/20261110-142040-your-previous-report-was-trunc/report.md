# Task 20261110-142040-your-previous-report-was-trunc
Goal: Your previous report was truncated. Do not modify any files.

Provide the complete TWF-02 findings, covering all six requested areas:

1. Commit discovery and filtering.
2. Training prompt and expected-output construction.
3. Source-context and diff collection.
4. Test execution and protected-file rules.
5. Deterministic train/held-out splitting.
6. Current limitations and gaps.

For each area, provide:
- Exact file paths and relevant function names.
- How the implementation actually works.
- Important limitations or missing behavior.

Do not summarize by saying an area is complete without evidence. Do not start TWF-03.
Status: ANSWERED

## Answer (no file changes were made)
TWF-02 findings (read-only; no files modified). Pipeline lives in ai/services/coding/training/ with settings in coding_agent/training.json (loaded by settings() in ai/services/coding/training/__init__.py).

1. COMMIT DISCOVERY AND FILTERING
- ai/services/coding/training/history.py: commits() runs `git log --no-merges --reverse --format=%H\x1e%P\x1e%s\x1e%b\x1f` via git() (subprocess, cwd=ROOT from ai/services/coding, 120s timeout, raises RuntimeError on nonzero exit). Returns {sha, parent, subject, body} oldest-first; optional limit takes the LAST `limit` rows (i.e. most recent commits).
- ai/services/coding/training/dataset.py: candidate(commit, cfg) filters: no_parent (sha with no parent), no_source_change (no file with source_ext .py/.js/.css/.html, excluding test files and blocked names via paths.is_blocked_name), no_django_test (no test file under test_prefixes core/tests/, tests/, ai/training/tests/), too_many_files (>max_source_files=6), protected_file (any src hits protected_reason from ai/services/coding/config), diff_size (empty diff or >max_diff_chars=12000), context_too_long (pre-change file contents >max_context_chars=14000). build() additionally drops commits whose tests fail (dropped:tests_do_not_pass). All drop reasons counted in a stats Counter.
- Limitations: test_prefixes includes tests/ but django_label() returns "" for top-level tests/ (browser E2E, not Django tests) so such commits are dropped as no_django_test; no author/date/message filtering beyond --no-merges; limit applies to raw commits before filtering so you may need more than `limit` commits to get N examples; only single-parent history assumed (parent = first %P entry).

2. TRAINING PROMPT AND EXPECTED-OUTPUT CONSTRUCTION
- dataset.py candidate() builds messages = [system: cfg["system_prompt"] (from training.json: 'reply with ONLY a unified diff... keep every file under 200 lines, never touch protected files'), user: 'TASK: <subject>\n<body>\n\nFILES BEFORE THE CHANGE:\n' + each source file's pre-change content (history.file_at(parent, f), '(new file)' if absent) joined with '### <path>', assistant: the real git diff (expected output). Written to coding_train.jsonl as {"messages": ...} per line by write().
- Limitations: prompt is only subject+body+before-state; no file list, no test descriptions, no repo structure; expected output is the raw redacted diff of source files only (test-file changes excluded from the diff but their labels are stored); no truncation strategy beyond the hard max_context_chars drop (an example is dropped entirely rather than trimmed).

3. SOURCE-CONTEXT AND DIFF COLLECTION
- history.py: changed_files(sha) via `git show --name-only --format= --no-renames`; file_at(sha, path) via `git show sha:path` (returns "" on error); diff_of(parent, sha, files) via `git diff --no-renames parent sha -- files`, passed through paths.redact() (credential-like masking from ai/services/investigation/paths); patch_files(patch) parses +++ b/ / --- a/ lines; apply_patch() does `git apply --check -` then `git apply --whitespace=nowarn -` so a bad patch changes nothing.
- Context = full pre-change content of every source file (not snippets); diff = source files only. Limitations: redaction quality depends on paths.redact patterns; renames unsupported (--no-renames) so a rename-heavy commit may show as delete+add and can trip size limits; file_at failure silently becomes empty string.

4. TEST EXECUTION AND PROTECTED-FILE RULES
- dataset.py run_tests(sha, labels, timeout): history.checkout(sha) creates a detached git worktree in a temp dir (worktree add --detach, 600s), runs `python manage.py test <labels>` (labels = django_label of the commit's test files), returncode 0 = pass; any exception = False; worktree removed in finally. verify_timeout_s=900.
- Protected files: candidate() drops any commit whose source files match protected_reason (ai/services/coding/config.py); scoring.py score() flags model answers that touch protected files (protected_touch) and treats that as an automatic no-pass; evaluate.py verdict() requires new model protected_touches == 0.
- Scoring (scoring.py): score() extracts patch (fenced ```diff or from 'diff --git'/'--- a/'), checks protected, applies on a fresh checkout of the PARENT commit, then overwrites the commit's real test files into that checkout and runs them (correct), and optionally runs area_labels() (Django test packages covering changed files minus the commit's own tests) to detect regressions, gated on baseline_ok() (area tests passed on parent already). No model judges anything.
- Limitations: test execution needs a working local env per old commit (DB setup, deps) inside the worktree; failures are indistinguishable from test failures (exception -> False); no parallelism; verify runs sequentially over all candidates and can be very slow (900s each).

5. DETERMINISTIC TRAIN/HELD-OUT SPLITTING
- dataset.py held_out(sha, cfg): `int(sha[:8], 16) % max(2, int(cfg["held_out_every"])) == 0` with held_out_every=5 in training.json. Same commit always lands in the same bucket; build() appends verified examples to out["held_out"] or out["train"] accordingly. write() emits coding_train.jsonl (messages only) and coding_heldout.json (full examples incl. tests/test_files/diff, needed by scoring).
- Limitations: split is per-commit, not per-file, so a test area touched by multiple commits can appear on both sides (area-level leakage possible); with held_out_every=5 roughly 1 in 5 verified examples is held out, but if few commits qualify the held-out set can be tiny (evaluation note in evaluate.py acknowledges 'one task is worth 100/tasks points'); no stratification by area/file.

6. CURRENT LIMITATIONS AND GAPS (summary)
- Only single-parent, non-merge commits; no filtering by author, date range, or commit-message keywords; `limit` counts raw commits pre-filter.
- Prompt construction is minimal (subject/body/before-files); no test expectations, no repo map; hard drops instead of truncation.
- Verification is all-or-nothing per commit with a 900s timeout and no distinction between environment failure and real test failure; worktree per run is expensive.
- Held-out split is a coarse hash modulo; no per-area isolation; small verified sets make the eval verdict noisy (verdict in evaluate.py requires >=5 point gain, no more regressions, zero protected touches, <=20% slower).
- Renames unsupported; redaction relies on paths.redact; no dedup of near-identical commits; no incremental/resumable dataset build (build() re-runs all verification); settings are one JSON file with no per-run override beyond the CLI.
- Entry points: scripts/agent_train.py (stages dataset/train/eval) and ai/training/management/commands/ai_training.py (business training, separate). stage.py run() gates on min_examples=30 verified examples before any fine-tune.

Not verified: I did not run the pipeline or tests; findings are from reading the six files above (history.py, dataset.py, scoring.py, evaluate.py, stage.py, coding_agent/training.json, training/__init__.py).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 115107, out 2421
