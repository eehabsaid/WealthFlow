# Task 20261113-063603-explain-how-build-data-flows-m
Goal: Explain how build_data_flows_markdown in core/ai_pack/knowledge/data_flows.py is generated and where it is written.
Status: ANSWERED

## Answer (no file changes were made)
build_data_flows_markdown() (core/ai_pack/knowledge/data_flows.py, line 67) generates the "How data flows" knowledge file by reading facts directly from code rather than typing them by hand. It assembles a list of Markdown parts and joins them with newlines. Each section is filled by a helper that introspects the real code: _asset_type_lines() reads ASSET_TYPES / REAL_ESTATE_ASSET_TYPES from core.constants and OtherAssetDetails fields; _asset_payment_rules() reads AssetPurchasePayment.payment_method choices and _asset_payment_requires_bank; _expense_rules() reads Expense.payment_method choices plus _expense_affects_balance / _expense_requires_bank from core/services/expenses/expense_balance_helpers.py; _mirror_lines() reads EXPENSE_SOURCE_TYPE_CHOICES and the category/subcategory name constants from the card-fee, credit-card and fixed-asset mirror services. Static prose lines (balance-entry effects, net-worth wording, double-counting warning) are written inline. Output: write_data_flows() (line 101) writes the string as UTF-8 with \n newlines to data_flows_path() = BASE_DIR/ai/knowledge/10_data_flows.md (FILE_NAME constant in ai/services/app_knowledge/constants.py). It is invoked via pack._write_knowledge(), registered as the "write_knowledge" extension in core/ai_pack/pack.py (line 66), and regenerated with `python manage.py generate_ai_knowledge`. A test compares the committed ai/knowledge/10_data_flows.md against build_data_flows_markdown() to prevent drift.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 24402, out 669
