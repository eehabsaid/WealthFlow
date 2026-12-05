# Task 20261113-063129-explain-how-normalize-spoken-t
Goal: Explain how normalize_spoken_text in ai/services/speech/text_prep.py normalizes text before speech.
Status: ANSWERED

## Answer (no file changes were made)
normalize_spoken_text (ai/services/speech/text_prep.py, lines 15-26) prepares raw text for TTS in three stages. First it coerces the input with str(text or ""). If the text contains any Arabic letters (counted by _arabic_letter_count over the U+0600-U+06FF range), it applies two Arabic-specific fixes: (1) it deletes parenthesized English glosses — a re.sub matching whitespace, an ASCII or full-width opening bracket, content that includes at least one Latin letter, and the matching closing bracket (（( ... ）) pattern) — so mixed-script annotations like "(net worth)" are dropped from the spoken output; (2) it converts the "/" separator into the Arabic word for "or" (" أو "). Then, regardless of language, it replaces backslashes with spaces and collapses all whitespace runs into single spaces via re.sub(r"\s+", " "), finally stripping leading/trailing whitespace. The result is a single clean, speakable string; it's called per line in speakable_text (headings have a trailing "." or ":" removed first) and per table row in _table_lines, before speech_chunks splits the output into <=3500-character chunks (max 12) for the TTS endpoint.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5705, out 334
