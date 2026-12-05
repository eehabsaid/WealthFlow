# Task 20261116-102657-where-is-auto-post-on-login-de
Goal: Where is `auto_post_on_login` (defined in `core/services/budgets/auto_post.py`) used in this project? List the files and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`auto_post_on_login` is used in three files:
1. **`core/services/budgets/auto_post.py`** — defines it: `def auto_post_on_login(user) -> int` (line 19), returning the number of recurring budget entries posted for that user.
2. **`core/authentication/views/api_views.py`** — `LoginAPIView.post` calls it (line 40) right after `login(request, user)` and includes the returned count in the JSON response as `"recurring_posted"`.
3. **`core/authentication/views/page_views.py`** — `login_view` calls it (line 34) after a successful form login, ignoring the return value, then redirects to `/`.

It is also exercised in tests: **`core/tests/budgets/test_recurring_auto_post.py`** imports and calls `auto_post_on_login(user)` to assert the posted-entry counts (0 or 1) across enabled/disabled and re-run scenarios. (Other matches for `recurring_auto_post_on_login` in `core/constants/user_scoped_settings.py`, `core/services/budgets/auto_post.py`'s `AUTO_POST_KEY`, `static/js/budgets/api.js`, `static/js/budgets/page.js`, and `tests/modules/recurring_auto_post.py` reference only the settings key, not the function.)

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 13192, out 469
