# Task 20261113-063157-explain-how-ext-of-and-kind-of
Goal: Explain how ext_of and kind_of in ai/services/attachments/extract.py classify an uploaded attachment.
Status: ANSWERED

## Answer (no file changes were made)
Both functions classify purely by the file name's extension, not its contents. ext_of(name) (lines 23-24) takes everything after the last dot, lowercased (name.rsplit('.', 1)[-1].lower()); a name with no dot yields ''. kind_of(name) (lines 27-29) maps that extension to one of three buckets via module-level sets: TABLE_EXT {csv, xlsx} -> 'table', TEXT_EXT {txt, md, pdf, docx} -> 'text', IMAGE_EXT {png, jpg, jpeg, webp} -> 'image'; anything else returns '' (unknown). extract() then rejects '' with AttachmentError('unsupported_type') (line 110-111). Note the classifier is extension-only: a 'report.xlsx' that is actually an image still becomes 'table', and a dotless or odd extension (e.g. 'tar.gz' -> 'gz') becomes unknown; case and whitespace in the name are handled only by .lower() and the literal set membership.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6479, out 304
