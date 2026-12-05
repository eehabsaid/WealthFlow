# Task 20261113-063630-explain-how-backuplistview-in-
Goal: Explain how BackupListView in core/views/settings/backup_views.py lists existing backups.
Status: ANSWERED

## Answer (no file changes were made)
BackupListView (core/views/settings/backup_views.py, lines 55-72) is a class-based View gated by PermissionRequiredMixin with required_key "settings_backuprestore". Its get(request) does the following: 1) Computes backups_dir as os.path.join(settings.BASE_DIR, "backups") and ensures it exists via os.makedirs(backups_dir, exist_ok=True). 2) Iterates os.listdir(backups_dir) and keeps only filenames ending in ".wfbackup". 3) For each, calls os.stat(filepath) and builds a dict with filename, size (stat.st_size), and created_at (datetime.fromtimestamp(stat.st_mtime).isoformat()). 4) Sorts the list newest-first (files.sort by created_at, reverse=True) and returns JsonResponse({"backups": files}). So it lists backups purely by scanning the filesystem's backups/ folder for *.wfbackup files — it does not query any database table — and reports each file's name, size in bytes, and its last-modified time as the creation time.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6490, out 274
