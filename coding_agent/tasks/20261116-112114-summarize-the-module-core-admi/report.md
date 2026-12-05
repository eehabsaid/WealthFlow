# Task 20261116-112114-summarize-the-module-core-admi
Goal: Summarize the module `core/admin.py`: its purpose and its public functions. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
core/admin.py (42 lines) registers the app's models with the Django admin site. It defines three custom ModelAdmins — PlanAdmin (lists code/name/is_active/sort_order, inline PlanPrice rows), SubscriptionAdmin (owner, plan, status, trial/period dates, gateway; filterable by status/plan/gateway, searchable by owner username/email), and InvoiceAdmin (owner, amount, currency, status, issued/paid dates; filterable by status/currency) — and plain-registers Company, SalaryEntry, Bank, BalanceEntry, BankCertificate, AppSettings, Currency, ExchangeRate, GoldPrice, PagePermission and CurrencyExchange. Its only 'public' names are the two admin classes (PlanPriceInline, PlanAdmin, SubscriptionAdmin, InvoiceAdmin); there are no functions. Purpose: enable sysadmins to manage billing plans/subscriptions/invoices and core reference data from /admin/.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 5126, out 234
