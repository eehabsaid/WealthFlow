# Task 20261112-142535-explain-how-documentvalidation
Goal: Explain how DocumentValidationMixin._extract_file validates an uploaded file.
Status: ANSWERED

## Answer (no file changes were made)
DocumentValidationMixin._extract_file (core/services/shared/document_service/validation_mixin.py, lines 53-78) validates an uploaded file in this order: (1) Presence: raises ValidationError('file_required') if uploaded_file is None. (2) It reads name, content_type (lowercased) and size from the upload via getattr. (3) Extension check: os.path.splitext(name)[1].lower() must be in ALLOWED_EXTENSIONS ({.pdf, .doc, .docx, .xls, .xlsx, .jpg, .jpeg, .png} from constants.py), else 'invalid_file_type'. (4) MIME check: if a content_type is present it must be in ALLOWED_MIME_TYPES (pdf, msword, docx, xls, xlsx, image/jpeg, image/png), else 'invalid_file_type'. (5) Size check: _max_upload_size() reads AppSettings 'documents_max_upload_mb' (default 10 MB, falls back to 10 if invalid or <=0); size must be >0 and <= max, else 'file_too_large'. (6) It then reads the actual bytes; if len(content) != size it trusts the real length and re-checks the >0 and <= max bounds ('file_too_large'). Finally it returns a FilePayload dataclass (name, mime_type, size, content), deriving the MIME from the extension via _mime_from_extension when no content_type was supplied (defaulting to application/octet-stream). Note it trusts the client-reported MIME/extension pair for the allow-list and does no magic-byte sniffing of the content.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 9207, out 431
