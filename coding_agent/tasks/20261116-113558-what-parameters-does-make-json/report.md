# Task 20261116-113558-what-parameters-does-make-json
Goal: What parameters does `make_json_http_request` in `ai/integrations/http.py` take, what does it return, and what happens on bad input? Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
make_json_http_request(url, method="POST", headers=None, payload=None, timeout=15, secrets=None) in ai/integrations/http.py sends a JSON request via urllib.request. Parameters: url (str); method (str, default "POST"); headers (dict[str,str] or None, merged over defaults User-Agent ai-app/1.0 and Accept application/json); payload (dict[str,Any] or None, JSON-encoded and sent only for POST/PUT/PATCH, adding Content-Type application/json); timeout (int, default 15); secrets (Sequence[str|None] or None, used by redact_secrets to scrub credentials from error messages/logs). It always returns a 3-tuple (data, status_code, error_message): on success (parsed JSON body, or {} if empty, the int status code, None); on HTTPError (None, the HTTP status code, the sanitized error string, optionally including the first 300 chars of the response body); on URLError or any other exception (None, status 0, the sanitized error string). Bad input does not raise: all exceptions are caught, redacted with redact_secrets, logged as a warning, and returned in the error slot. Note: a payload is silently ignored for non-POST/PUT/PATCH methods (no body sent).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5637, out 355
