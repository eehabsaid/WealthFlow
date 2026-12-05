# Task 20261112-090730-explain-how-the-financial-advi
Goal: Explain how the financial advisor's portfolio optimizer uses expense and income data to make a recommendation.
Status: ANSWERED

## Answer (no file changes were made)
The financial advisor's portfolio optimizer (`core/services/financial_advisor/portfolio_optimizer_service/`) uses expense and income data in three places:

1. **Monthly expense baseline** (`expense_income.py`, `_month_expense_baseline` / `_monthly_expense_average`): It sums `Expense.amount_base` for the owner over the last 180 days and divides by the number of distinct months that actually have expense rows (falling back to /6 if there are expenses but no distinct months, or 0 if none). A `monthly_expenses_override` can replace this value (used e.g. for scenario testing).

2. **Emergency fund months** (`payload_metrics.py`): `liquid_for_emergency = cash + certificates` (gold excluded) divided by the monthly expense average. This drives the `emergency_fund` health metric (weight 0.20 in the weighted health score) and is the input to the top-severity recommendation: if `emergency_months < 6.0`, `_recommendations` (`recommendations.py`) emits `portfolio_optimizer_rec_emergency_fund_low` with severity **high**. The payload also exposes an `expense_baseline` block (avg_monthly_expenses, liquid_for_emergency, baseline_months, window=180 days, and emergency_fund_months, which is null when no expenses are recorded) so consumers can see the basis.

3. **Monthly income** (`expense_income.py`, `_latest_monthly_income`): current monthly salary (`get_current_monthly_salary`) plus certificate interest income from the net-worth portfolio components. In `payload_metrics.py`, `monthly_cash_flow = income − expenses`; if positive, it adds up to +4 points to the weighted health score (capped at 4.0, scaled by cash-flow-to-expenses ratio).

So the recommendation flow is: expenses → monthly average → emergency-fund months → high-severity 'emergency fund low' recommendation + liquidity-gap health explanation; income → cash-flow bonus to the overall health score. Certificate maturing within 90 days additionally adds an info-level 'upcoming maturities boost liquidity' recommendation (`payload.py`). The final `payload()` assembles health score, allocation cards, recommendations, and opportunities, consumed by the AI advisor via `core/ai_pack/tools/scenario.py` and `core/services/financial_advisor/registry.py`.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 77504, out 990
