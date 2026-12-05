# Task 20261113-063754-explain-how-parse-yes-no-in-ai
Goal: Explain how parse_yes_no in ai/services/protocol.py reads a model reply.
Status: ANSWERED

## Answer (no file changes were made)
parse_yes_no (ai/services/protocol.py, line 23) implements a strict one-word protocol: (1) it takes the raw model reply (str or None) and converts it with str(raw or ""); (2) it strips any  think...  block with a regex (case-insensitive) replacing it with a space; (3) it extracts alphabetic tokens with the _TOKEN regex ([A-Za-z]+) — this drops markdown, punctuation, numbers; (4) if there are zero tokens or more than one word, it returns None ("no usable answer", so the caller falls back to its structural evidence rule); (5) otherwise it uppercases the single token and returns True for "YES", False for "NO", and None for anything else (e.g. gibberish or another language). It is part of the fixed English backend↔model protocol in this module, and replies are logged via log_reply at WARNING level.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7582, out 337
