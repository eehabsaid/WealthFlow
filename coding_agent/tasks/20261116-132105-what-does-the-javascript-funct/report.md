# Task 20261116-132105-what-does-the-javascript-funct
Goal: What does the JavaScript function `showCenterAlert` in `static/js/app/center_alert.js` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
`showCenterAlert(msg, type = "error")` displays a centered, full-screen overlay alert for blocking validation errors (e.g. certificate balance-deduction failures). Behavior: (1) It finds the mount point `#center-alert-container`; if that element doesn't exist, it falls back to the existing corner toast by calling `showToast(msg, type)` and returns. (2) Otherwise it generates a unique id (`center-alert-<timestamp>`), picks a border color — green (`--accent-green`) when `type === "success"`, red (`--accent-red`) otherwise — and appends an overlay div containing a card with the message, a colored left border, and a close button. (3) It wires up two dismissal paths: clicking the close button, or clicking the overlay background itself (checking `e.target === overlay`) removes the element. There is deliberately no auto-dismiss — the alert stays until the user closes it, because it signals an action the user must take (e.g. fixing a bank/currency mapping or balance). Note: the message `msg` is inserted via template string without HTML escaping, and the function is a standalone addition that does not modify `showToast`/`#toast-container`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5367, out 305
