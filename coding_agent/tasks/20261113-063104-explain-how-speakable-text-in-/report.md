# Task 20261113-063104-explain-how-speakable-text-in-
Goal: Explain how speakable_text in ai/services/speech/text_prep.py turns markdown into speakable text.
Status: ANSWERED

## Answer (no file changes were made)
speakable_text (ai/services/speech/text_prep.py:41) converts a markdown answer into one plain text line per structural element, ready for TTS. How it works:

1. **Block parsing** — it calls `parse_markdown()` from `ai/services/exports/document.py`, which strips the app's own download links and classifies each line into `Block` objects: `heading` (# removed, level kept), `bullet` (-/* removed), `text` (paragraphs, ordered items normalized to "1. ...", quotes with > removed, code-block lines kept as text), and `table` (pipe-separated cells split into header + rows). Inline markdown is handled by `plain()`, which removes `**bold**`, backtick code and `[text](url)` (keeping only the link text).

2. **Per-block rendering** — for each block:
   - **table** → `_table_lines()` renders each row as "header: cell, header: cell" pairs (empty header/cell pairs are dropped), each normalized and terminated with a period, so a table is spoken as a series of labeled sentences.
   - **heading** → the text is normalized, trailing "."/":" removed, and a "." appended.
   - **everything else** → `plain(block.text)` is normalized and emitted as-is.
   Empty results are skipped; lines are joined with "\n".

3. **`normalize_spoken_text()` (line 15)** does the actual symbol/word cleanup: if the text contains Arabic letters, it deletes parenthesized English glosses like "(word)" / "（…）" and rewrites "/" as " أو " ("or"); for all text it turns backslashes into spaces and collapses whitespace.

4. **Chunking** — the downstream `speech_chunks()` (line 70) splits that output on line boundaries, breaking any line longer than `CHUNK_CHARS` (3500, under common TTS 4096-char input limits) at the last sentence/word boundary, and caps the result at `MAX_CHUNKS` (12) chunks.

In short: structural parsing → one normalized plain line per heading/paragraph/bullet/table row → sentence-boundary chunking for the TTS endpoint. No file changes needed.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11566, out 599
