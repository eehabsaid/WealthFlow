# Task 20261112-091051-explain-what-happens-if-a-rest
Goal: Explain what happens if a restore is interrupted partway through.
Status: ANSWERED

## Answer (no file changes were made)
An interrupted restore is table-atomic, not whole-database-atomic. Here's exactly what happens:

1. **Per-table transactions commit as they go.** In `core/services/restore/restore_loop_phase.py`, each table file is restored inside its own `with transaction.atomic():` block (lines 65–73). That means every table that finished before the interruption is already committed to the database — they are NOT rolled back. Only the table being written at the moment of interruption is rolled back (its in-flight transaction is aborted when the process dies), so you won't end up with a half-written table.

2. **No post-restore balance sync.** `run_post_restore_sync()` (the balance recalculation) is only called in `restore_data.py` after `run_restore_loop` returns successfully (lines 128–134). If you're interrupted mid-loop, that sync never runs, so balances may be inconsistent with the partially-restored data.

3. **Signals are always reconnected.** `disconnect_restore_signals()` is called before the loop and `reconnect_signals()` runs in a `finally` block (restore_loop_phase.py lines 84–87), so signal state is restored even on error — unless the process is killed hard (kill -9 / power loss), in which case the Django process is gone and reconnecting is moot, but no persistent damage comes from it.

4. **Result: a partially restored database.** Tables are processed in dependency order (numeric prefix order from `export_order.py`), so earlier (dependency) tables are restored and later (dependent) tables are missing. The database is left in a mixed state: some models from the backup, some from the pre-restore state.

5. **Recovery options:**
   - Re-run the same restore. Default mode uses `bulk_create(ignore_conflicts=True)` (table_restore.py lines 99–106), so already-restored rows are skipped, not duplicated — re-running is safe and idempotent for the non-overwrite path. With `--overwrite`, rows are matched by natural key/PK and updated, also safe to re-run.
   - Then the post-restore balance sync will run to completion this time, reconciling balances.
   - If you want a clean slate instead, restore from your pre-restore database backup first.

In short: interruption leaves a committed partial restore (no half-tables), skips the balance sync, and is safely recoverable by simply re-running `manage.py restore_data` on the same `.wfbackup` file.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 23176, out 788
