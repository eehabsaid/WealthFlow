# Task 20261113-085713-this-document-should-not-apply
Goal: this document should not apply 200 lines limit on it
Status: ANSWERED

## Answer (no file changes were made)
The 200-line limit is enforced from coding_agent/config.json ("max_file_lines": 200, used by ai/services/coding/verify.py::line_limits). That file is agent-internal and read-only for coding tasks (per coding_agent/README.md: "Change config.json and skills/ by hand"), so I cannot add a per-document exemption in a plan. Also, I have no evidence of which specific document you mean. Please do it by hand: in coding_agent/config.json add the exempt document's path (e.g. an "exempt_line_limit" list next to "max_file_lines"), and if you want the code to honor it, I can then update ai/services/coding/verify.py to skip matching files — tell me the document path and I will plan that change.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 140580, out 3965
