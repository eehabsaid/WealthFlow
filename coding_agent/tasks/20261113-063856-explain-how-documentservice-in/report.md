# Task 20261113-063856-explain-how-documentservice-in
Goal: Explain how DocumentService in core/services/shared/document_service/service.py combines its mixins.
Status: ANSWERED

## Answer (no file changes were made)
DocumentService is a pure composition class (core/services/shared/document_service/service.py). It inherits from two mixins with an empty body (`class DocumentService(DocumentValidationMixin, DocumentCrudMixin): pass`), so it contributes no methods of its own — it just merges both parent namespaces via normal MRO.

- DocumentValidationMixin (validation_mixin.py) supplies private helpers: _max_upload_size (AppSettings documents_max_upload_mb, default 10 MB), _get_parent_model / _get_parent_instance (resolves PARENT_MODEL_MAP keys, enforces ownership via owner or asset__owner), _extract_file (validates extension/MIME/size, returns a FilePayload), _mime_from_extension, _validate_category (checks DOCUMENT_CATEGORIES per parent type), and _hash_content (SHA-256).
- DocumentCrudMixin (crud_mixin.py) supplies the public API: list_documents, upload_document (extracts file, validates category, dedupes by file_hash+name+size, creates the Document row), get_document (ownership-aware lookup), replace_document, delete_document, get_document_content, and categories_for_parent.

The two are linked one-directionally: the CRUD methods call the validation mixin's private helpers (self._get_parent_instance, self._extract_file, self._validate_category, self._hash_content), so DocumentService exposes only the CRUD surface while all checking lives in the validation mixin. There are no attribute conflicts, so default MRO resolution works without overrides.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 14225, out 454
