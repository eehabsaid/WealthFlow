# Task 20261116-103520-where-is-save-upload-defined-i
Goal: Where is `save_upload` (defined in `ai/services/attachments/__init__.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: COMPLETED

## Work done
- P1 Search for save_upload references: done - save_upload is used in exactly one place outside its definition: ai/views/ai_chat/ai_attachment_views.py. In AIAttachmentUploadView.post (line 28) it is imported (line 7) and called as save_upload(request.user, upload.name, upload.read()) to store the uploaded file bytes as an AIAttachment for the requesting user; on AttachmentError it returns a 400 JSON error, otherwise it returns 201 with the at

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

Tokens (as reported by the provider): in 6540, out 335

## Agent's own summary (unverified claims)
- save_upload is used in exactly one place outside its definition: ai/views/ai_chat/ai_attachment_views.py. In AIAttachmentUploadView.post (line 28) it is imported (line 7) and called as save_upload(request.user, upload.name, upload.read()) to store the uploaded file bytes as an AIAttachment for the requesting user; on AttachmentError it returns a 400 JSON error, otherwise it returns 201 with the attachment's to_dict(). ai/services/attachments/__init__.py only defines it (lines 9, 13). No other fi
