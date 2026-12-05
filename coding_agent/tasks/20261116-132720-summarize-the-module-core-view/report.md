# Task 20261116-132720-summarize-the-module-core-view
Goal: Summarize the module `core/views/import_views.py`: its purpose and its public functions. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/views/import_views.py (70 lines) provides two thin class-based JSON views for the expense-import feature. ImportPreviewView handles POST multipart/form-data with a `file` (CSV or XLSX); after `_api_auth_required`, it calls `ImportService.preview(uploaded_file)` and returns the parsed headers, a suggested column mapping, a sample, and all parsed rows. It maps `UnsupportedFileTypeError` → 400 `unsupported_file_type` and `EmptyFileError` → 400 `empty_file`, and 400 `no_file` when no file is uploaded. ImportConfirmView handles POST JSON `{mapping, rows, currency_id, category_id, payment_method, skip_duplicates}`; it validates that `rows` is a non-empty list and `mapping` has `date` and `amount`, then calls `ImportService.confirm(request.user, rows, mapping, ...)` (payment_method defaults to "Cash", skip_duplicates to True) and returns the result. Both views delegate all business logic to `core.services.import_data.ImportService`; the public names are ImportPreviewView and ImportConfirmView. No changes were made.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5595, out 308
