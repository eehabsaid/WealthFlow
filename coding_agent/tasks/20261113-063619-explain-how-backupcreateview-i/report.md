# Task 20261113-063619-explain-how-backupcreateview-i
Goal: Explain how BackupCreateView in core/views/settings/backup_views.py creates a backup.
Status: ANSWERED

## Answer (no file changes were made)
BackupCreateView is a thin wrapper around the `backup_data` management command. On POST (GET is forwarded to it), it first checks the `download` query param. If `download=true`, it creates a temp directory with `tempfile.mkdtemp()`, generates a filename `wealthflow_backup_<YYYYmmdd_HHMMSS>.wfbackup`, calls `call_command("backup_data", output=temp_dir, filename=filename)`, and streams the result back as a `FileResponse` with `Content-Disposition: attachment`. If not downloading, it ensures the default `BASE_DIR/backups/` directory exists (`os.makedirs(..., exist_ok=True)`), runs the same `backup_data` command with `output=backups_dir`, and returns `JsonResponse({"success": True, "filename": ...})`. Any exception is caught and returned as a 500 JSON error. The actual work—serializing every model in the dependency order defined in `core/services/backup_serializer/export_order.py` into the `.wfbackup` file—lives in the `backup_data` command, not the view. Note the view does not call `_api_auth_required(request)` directly; authorization is handled by the `PermissionRequiredMixin` base class (`required_key = "settings_backuprestore"`).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10867, out 384
