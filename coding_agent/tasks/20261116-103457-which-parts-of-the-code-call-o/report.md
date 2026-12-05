# Task 20261116-103457-which-parts-of-the-code-call-o
Goal: Which parts of the code call or import `account_delete` from `core/views/account_views.py`? Say briefly what each caller needs it for. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
Only one direct code caller imports `account_delete` from `core/views/account_views.py`: `core/urls/account_urls.py:7`, which registers it at the route `api/account/delete/`. Everything else reaches it through that URL: (1) `static/js/billing/account_data.js:78` — the frontend account-data screen POSTs to `/api/account/delete/` to let the user permanently delete their account (it is exempt from the subscription lock); (2) `core/tests/account/test_account_data.py` (lines 74–105) — unit tests exercising the endpoint's responses (409 conflict, 200 success with confirm+password); (3) `tests/modules/billing_account.py:40` — a browser E2E test that POSTs a wrong password and checks the refusal. No other modules import the function.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 7591, out 345
