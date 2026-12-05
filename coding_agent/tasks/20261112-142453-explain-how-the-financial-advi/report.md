# Task 20261112-142453-explain-how-the-financial-advi
Goal: Explain how the financial advisor registry maps each tab to its payload function.
Status: ANSWERED

## Answer (no file changes were made)
The financial advisor registry lives in core/services/financial_advisor/registry.py. It defines one small wrapper function per advisor service (e.g. _fetch_overview_payload calls OverviewService(owner, today=today).payload(), _fetch_cash_flow_payload calls CashFlowForecastService(...).payload(), etc.) and maps each UI tab's service key to its wrapper in the ADVISOR_SERVICE_PROVIDERS dict: overview, cash_flow, wealth_growth, portfolio_optimizer, goal_planning, risk_analysis, spending_intelligence, opportunity_detection, performance, what_if_simulator, scenario_planner. Lookup is done by get_financial_advisor_payload(service_key, owner, today), which normalizes the key (strip/lowercase), fetches the callable from the dict, calls it, and returns {} for an unknown key or on exception (logging a warning). get_available_advisor_services() returns the dict's keys. The registry is exposed to the AI layer through core/ai_pack/pack.py (advisor_services / advisor_payload hooks, which the ai package reaches via ai.packs), so callers like ai/services/context_builder_service/service.py and core/ai_pack/agents/advisor_agent.py resolve a tab/action key to its payload without importing the concrete service classes.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 23497, out 548
