"""Balance module phase 5: Credit Card Payment CRUD (funded E2E bank, balance + expense-mirror checks)."""

from tests.modules.balance.cash_outflow import run_cash_outflow_crud


def test_credit_card_payment(context, reporter, screenshot_logger):
    run_cash_outflow_crud(context, reporter, screenshot_logger, {
        "entity": "Credit Card Payment",
        "api_url": "/api/credit-card-payments/",
        "list_key": "credit_card_payments",
        "tab": "credit_card_payment",
        "show_fn": "showCreditCardPaymentModal",
        "delete_fn": "deleteCreditCardPayment",
        "form_selector": "#creditCardPaymentForm",
        "bank_selector": "#ccp_bank",
        "amount_selector": "#ccp_amount",
        "shot_name": "credit_card_payment_modal",
        "mirror_type": "credit_card_payment",
        "create_amount": "60.00",
        "edit_amount": "80.00",
    })
