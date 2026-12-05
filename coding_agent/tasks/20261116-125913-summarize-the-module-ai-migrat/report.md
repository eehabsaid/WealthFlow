# Task 20261116-125913-summarize-the-module-ai-migrat
Goal: Summarize the module `ai/migrations_support.py`: its purpose and its public functions. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
ai/migrations_support.py (80 lines) provides helpers for the ai app's initial migration (ai/migrations/0001_initial) so it works whether or not the host project already created the AI tables. Its purpose: make the ai app's migration idempotent and preserve existing ContentType rows.

Contents:
- Constants: NEW_LABEL = "ai" and MODELS (the 9 ai model names).
- _legacy(): reads optional host hooks from settings, AI_LEGACY_APP_LABEL (old ContentType app label) and AI_LEGACY_CREATOR_NODES (host migration nodes that already create the AI tables); both unset on a fresh host.
- _core_history_creates_tables(connection): checks the migration graph to see if another chain will create the tables.
- CreateModelIfMissing: a subclass of migrations.CreateModel whose database_forwards skips table creation if the table already exists or core will create it, and whose database_backwards is a no-op (never drops data on reversal).
- _assigned(apps, db, ct_row): True if any permission of a ContentType row is granted to a group or user.
- _relabel(apps, schema_editor, src, dst): moves ContentType rows from src to dst, keeping the oldest id and deleting unassigned duplicates (skips if django_content_type is absent or a duplicate is assigned).

Public entry points used by the migration: the CreateModelIfMissing class, and the run Python functions relabel_forward(apps, schema_editor) and relabel_backward(apps, schema_editor), which relabel ContentType rows between the legacy label and "ai" (no-op when no legacy label is set). The _-prefixed functions are internal helpers.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5746, out 414
