# Task 20261112-104327-explain-how-document-and-its-g
Goal: Explain how Document and its GenericForeignKey are queried when listing all attachments for one record.
Status: COMPLETED

## Work done
- P1 Locate the Document model and its GenericForeignKey definition. + 1 more: done - S1: Document is defined in core/models/documents.py — it stores the GenericForeignKey as content_type (FK to ContentType) + object_id (PositiveIntegerField) with parent_object = GenericForeignKey("content_type", "object_id"), plus a redundant parent_object_type CharField; Meta defines a composite index on [parent_object_type, content_type, object_id] and ordering [-upload_date, -id]. S2: Listing h

## Files changed (exact state)
- none

## Verification
Overall: NOT VERIFIED (nothing ran)
Checks: 0 passed, 0 failed, 1 skipped, 0 not run
Automated tests: no automated test step was configured for these files
Browser E2E: NOT PERFORMED (no UI files changed, so it was not required)
- checks: SKIPPED - no files were written

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 20042, out 632

## Agent's own summary (unverified claims)
- S1: Document is defined in core/models/documents.py — it stores the GenericForeignKey as content_type (FK to ContentType) + object_id (PositiveIntegerField) with parent_object = GenericForeignKey("content_type", "object_id"), plus a redundant parent_object_type CharField; Meta defines a composite index on [parent_object_type, content_type, object_id] and ordering [-upload_date, -id]. S2: Listing happens in core/services/shared/document_service/crud_mixin.py DocumentCrudMixin.list_documents — it 
