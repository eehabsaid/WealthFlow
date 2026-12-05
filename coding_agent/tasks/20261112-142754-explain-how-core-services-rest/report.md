# Task 20261112-142754-explain-how-core-services-rest
Goal: Explain how core/services/restore/table_restore.py restores one table from the backup archive.
Status: ANSWERED

## Answer (no file changes were made)
core/services/restore/table_restore.py restores one table via restore_table(model_class, lookup_field, rows, overwrite, dry_run, username_cache). It first builds a field map (get_field_map: attname -> concrete field). For each row it builds model kwargs with build_instance_kwargs (which coerces serialized values — datetimes, decimals, binary — via helpers.coerce_field). Then one of four paths:
1) dry_run: counts the row as created and does nothing.
2) Natural-key restore (uses_natural_restore): ContentType, Permission and auto-created auth link tables are matched by their natural identity (app_label/model, content_type+codename, or the FK pair) with get_or_create, never touching PKs (natural_restore.py).
3) overwrite=True with a lookup_field: looks up the existing row by the natural-key field (plus owner_id for per-user catalog models to avoid MultipleObjectsReturned); if found it copies all kwargs except id/lookup field and saves (counts updated); if not found it deletes any row holding the backup PK to avoid a collision, then creates with the backup PK (counts created).
4) Otherwise (no overwrite): bulk_create([obj], ignore_conflicts=True) so existing PKs are simply skipped; failures count as skipped.
Returns (created, updated, skipped) counts. The whole thing is a per-row loop, so a 'table' is restored row by row.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 15831, out 465
