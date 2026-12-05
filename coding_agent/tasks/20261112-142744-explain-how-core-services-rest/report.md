# Task 20261112-142744-explain-how-core-services-rest
Goal: Explain how core/services/restore/natural_restore.py restores ContentType and Permission rows.
Status: ANSWERED

## Answer (no file changes were made)
core/services/restore/natural_restore.py handles rows whose integer primary keys are not portable across databases. `natural_restore_row()` branches on the model: (1) ContentType — calls `ContentType.objects.get_or_create(app_label=..., model=...)`, the natural key (app_label, model); returns "created" if a new row was made, "skipped" if it already existed (existing rows are never touched). (2) Permission — if the row's `content_type_id` is missing (its model no longer exists in the code base) it returns "skipped"; otherwise `Permission.objects.get_or_create(content_type_id=..., codename=..., defaults={"name": ...})`, using the natural key (content_type, codename). If the row already exists, `overwrite=True`, and the backup's `name` differs, it updates only `name` via `save(update_fields=["name"])` and returns "updated"; otherwise "created"/"skipped". (3) Auto-created auth link tables (user-group, user-permission, group-permission, detected via `model_class._meta.auto_created` in `uses_natural_restore`) — identity is the pair of foreign keys: it collects the concrete relation fields' attnames from kwargs, skips if any is None, and does `get_or_create(**fks)`. The module docstring explains why: the pk-preserving restore path used for other tables would delete an existing Permission/ContentType holding that id and silently cascade through every link to it, so this path never sets or deletes a primary key — it only ever creates or (in the Permission case) updates the name.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5273, out 402
