# Task 20261116-125531-what-is-core-views-dashboard-v
Goal: What is `core/views/dashboard_views.py` for? List its main functions or classes with one line each. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/views/dashboard_views.py provides the dashboard page and its summary API. Main parts: `index` — login-required view that renders `index.html` (the dashboard page); `DashboardSummaryView` — GET JSON endpoint returning salary KPIs (paid/bonus/expected totals), bank-certificate totals and expiring-soon list, active cert-maturity reminders, base-currency balance, and net-worth components (via NetWorthService); `_parse_iso_date` — small helper to coerce ISO date strings to date objects; `_api_auth_required` — returns a 401 JsonResponse when the request is unauthenticated.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6546, out 168
