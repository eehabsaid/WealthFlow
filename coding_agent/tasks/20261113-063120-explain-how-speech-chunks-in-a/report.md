# Task 20261113-063120-explain-how-speech-chunks-in-a
Goal: Explain how speech_chunks in ai/services/speech/text_prep.py splits a long answer into chunks.
Status: ANSWERED

## Answer (no file changes were made)
speech_chunks (ai/services/speech/text_prep.py:70-81) works in three stages. 1) speakable_text() converts the Markdown answer to plain text with one line per heading, paragraph, bullet, or table row (tables become 'header: cell' lines), normalizing each line (removing Arabic-context English glosses, verbalizing '/' to 'أو', collapsing whitespace). 2) Each line is further split by _split_long(): while a line exceeds the limit (default CHUNK_CHARS=3500, below the 4096-char limit of common TTS APIs), it cuts at the last '. ' or ' ' before the limit (falling back to a hard cut at the limit). 3) The resulting pieces are packed greedily into chunks: a piece is appended to the current chunk with a newline unless current + 1 + piece would exceed the limit, in which case the current chunk is closed and a new one started. Finally the list is truncated to max_chunks (default MAX_CHUNKS=12), so very long answers are spoken only up to 12 chunks. No code changes were made; this is a read-only explanation.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5691, out 313
