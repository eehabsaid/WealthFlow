# Task 20261112-142547-explain-how-documentvalidation
Goal: Explain how DocumentValidationMixin._max_upload_size is determined.
Status: ANSWERED

## Answer (no file changes were made)
DocumentValidationMixin._max_upload_size (core/services/shared/document_service/validation_mixin.py, lines 25-33) reads a runtime setting via AppSettings.get("documents_max_upload_mb", "10"). It parses the value as a float; if the value is missing, not numeric (TypeError/ValueError), or <= 0, it falls back to 10 MB. Finally it converts megabytes to bytes: int(mb * 1024 * 1024), so the default is 10 * 1024 * 1024 = 10485760 bytes. The caller _extract_file uses this as the max file size and raises ValidationError("file_too_large") when the uploaded file's size exceeds it.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 3608, out 242
