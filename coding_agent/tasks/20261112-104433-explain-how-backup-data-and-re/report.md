# Task 20261112-104433-explain-how-backup-data-and-re
Goal: Explain how backup_data and restore_data use the same export_order list to guarantee round-trip consistency.
Status: ANSWERED

## Answer (no file changes were made)
Both commands walk the same single source of truth, `get_model_export_order()` in `core/services/backup_serializer/export_order.py`, which returns an ordered list of `(prefix, Model, natural_key_field)` tuples arranged in FK-dependency order (ContentType/Group/User/Currency first, assets and their detail rows after their FixedAsset, AI/billing/audit tables last). The shared prefix string is what ties export to restore:

1. Export (`backup_data.py`, line 126): iterates `for prefix, model_class, _ in export_order`, serializes every row of each model, and writes each table to the ZIP as `f"{prefix}_{model_name}.json"` (e.g. `03_currency.json`). So the dependency order is baked into the file names, and the manifest records row counts and per-file SHA-256 checksums.

2. Restore (`restore_data.py` → `core/services/restore/`): `manifest_phase.validate_manifest` first verifies every checksum, then selects the table files and sorts them by their numeric prefix (`re.match(r"^\d{2}[a-z]?_.*\.json$", ...)`; lettered prefixes like `02b`/`09b` let models be inserted between numbered entries without renumbering). `run_restore_loop` then restores the tables in exactly that order, and `table_restore.restore_table` uses the same `natural_key_field` (third tuple element) that export recorded: with `--overwrite` it matches existing rows by that natural key (plus `owner_id` for per-user catalogs) instead of touching PKs, and models flagged via `uses_natural_restore` (e.g. ContentType/Permission) are always keyed by natural key because their ids differ between databases.

Round-trip consistency therefore comes from: (a) one list defines both the set of tables and their order, so parents are always written before and restored before their children; (b) the prefix in the file name is the only ordering mechanism on restore, so it can't drift from the export list; (c) natural-key matching on restore means rows map back to the same logical record even when PKs differ; (d) `core/tests/system/test_backup_coverage.py` fails if a model is missing from the list, preventing a silent coverage gap. Note: I only read the code — I did not run the backup/restore commands or the coverage test.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 56996, out 845
