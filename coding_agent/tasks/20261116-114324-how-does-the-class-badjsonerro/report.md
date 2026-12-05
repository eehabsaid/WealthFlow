# Task 20261116-114324-how-does-the-class-badjsonerro
Goal: How does the class `BadJsonError` in `ai/utils/json_body.py` work? List its methods and say what each one is for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
BadJsonError (ai/utils/json_body.py, lines 13-19) is a subclass of json.JSONDecodeError used for malformed JSON request bodies. It has two methods: (1) __init__(self, message=DEFAULT_MESSAGE) — calls super().__init__(message, "", 0) with empty doc and position 0 so it behaves like a real JSONDecodeError, then stores the message on self.message (defaults to "Invalid JSON body"); (2) __str__(self) — returns self.message so the exception prints the friendly message instead of the JSONDecodeError tuple. Because it subclasses json.JSONDecodeError, existing except (json.JSONDecodeError, ValueError) blocks still catch it, and any uncaught BadJsonError is turned into a 400 by JsonBodyErrorMiddleware (see module docstring).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5264, out 237
