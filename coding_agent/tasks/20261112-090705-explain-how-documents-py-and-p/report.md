# Task 20261112-090705-explain-how-documents-py-and-p
Goal: Explain how documents.py and photos.py attach files to other records.
Status: ANSWERED

## Answer (no file changes were made)
Both models store file bytes in the database (BinaryField) and link to a parent record, but they use different attachment mechanisms.

**core/models/documents.py — `Document` (generic, polymorphic)**
- Attaches to ANY model via Django's generic relation: `content_type` (FK to `ContentType`) + `object_id` (PositiveIntegerField), exposed as `parent_object = GenericForeignKey("content_type", "object_id")`. A denormalized `parent_object_type` CharField (indexed, plus a composite index on [parent_object_type, content_type, object_id]) is kept for quick grouping/filtering.
- Stores the file inline: `file_content` BinaryField, plus `original_file_name`, `mime_type`, `file_size`, `file_hash` (dedupe), `document_category`, `uploaded_by`, `notes`, `upload_date`.
- Writes go through `core/services/shared/document_service/crud_mixin.py` (`DocumentCrudMixin`): `upload_document(parent_type, parent_id, ...)` resolves the parent instance (`_get_parent_instance`), gets its `ContentType`, validates the category for that parent type, checks for duplicates by hash/name/size, then `Document.objects.create(...)` with the content_type/object_id pair. `list_documents` filters on the same triple; `get_document` enforces ownership by resolving `doc.parent_object` (falling back to `parent.asset.owner`); `replace_document`/`delete_document` operate by id.

**core/models/photos.py — `AssetPhoto` (specific, direct FK)**
- Attaches to a single concrete model only: `asset = models.ForeignKey(FixedAsset, on_delete=models.CASCADE, related_name="photos")`. No ContentType needed.
- Stores the image inline: `image_data` BinaryField, `filename`, `mime_type`, `title`, `uploaded_at`. `to_dict()` returns a URL `/api/fixed-assets/photo/{id}/`.
- Writes go through `core/views/fixed_assets/fixed_asset_photo_views.py`: `FixedAssetPhotoView.post` looks up the asset with `owner=request.user`, reads each uploaded file and calls `AssetPhoto.objects.create(asset=asset, image_data=file.read(), ...)`; `delete` removes by `asset_id`+owner; `AssetPhotoView.get` streams `image_data` back as an HttpResponse with the stored mime_type. Ownership is enforced by scoping queries to `asset__owner=request.user`.

**Summary of the difference:** `Document` is a generic attachment usable on any model (ContentType/GFK + denormalized type string) managed through a shared document service with category validation and duplicate detection; `AssetPhoto` is a fixed one-to-many attachment only for `FixedAsset` (plain FK, related_name `photos`) managed directly in the fixed-asset photo views. Both keep file bytes in the DB rather than on the filesystem.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 40774, out 940
