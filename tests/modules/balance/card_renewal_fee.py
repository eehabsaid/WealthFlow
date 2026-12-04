"""Balance module phase 6: Card Renewal Fee CRUD (funded E2E bank, balance + expense-mirror checks)."""

from tests.modules.balance.cash_outflow import run_cash_outflow_crud


def test_card_renewal_fee(context, reporter, screenshot_logger):
    run_cash_outflow_crud(context, reporter, screenshot_logger, {
        "entity": "Card Renewal Fee",
        "api_url": "/api/card-renewal-fees/",
        "list_key": "card_renewal_fees",
        "tab": "card_renewal_fee",
        "show_fn": "showCardRenewalFeeModal",
        "delete_fn": "deleteCardRenewalFee",
        "form_selector": "#cardRenewalFeeForm",
        "bank_selector": "#crf_bank",
        "amount_selector": "#crf_amount",
        "shot_name": "card_renewal_fee_modal",
        "mirror_type": "card_renewal_fee",
        "create_amount": "35.00",
        "edit_amount": "55.00",
    })
