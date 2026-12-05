# Task 20261112-142439-explain-how-stripegateway-crea
Goal: Explain how StripeGateway.create_checkout builds a checkout session for an invoice.
Status: ANSWERED

## Answer (no file changes were made)
StripeGateway.create_checkout (core/services/billing/stripe_gateway.py:86-110) builds a Stripe Checkout Session in these steps:

1. Config & eligibility: It loads the decrypted Stripe credentials via get_config(), takes the currency from invoice.currency.code, and calls is_configured(code). That check requires BOTH the secret key and the webhook secret to be set AND the currency to appear in the configured stripe_currencies list (default USD,EUR,GBP). If not configured for that currency it raises GatewayError.

2. Return address: It requires a site base URL (return_base, trailing slash stripped). Without one it raises GatewayError, because Checkout needs success/cancel URLs. Both success_url and cancel_url point to "{base}/#billing-plans" (the in-app billing plans fragment).

3. Form payload (form-encoded, sent to /checkout/sessions): 
   - mode=payment (one-off, not subscription).
   - client_reference_id = "wf-inv-" + invoice.id (MERCHANT_PREFIX) and metadata[invoice_id] = invoice.id, so Stripe and webhooks can tie the payment back to the invoice.
   - A single line item: quantity 1, price_data.currency = code.lower(), unit_amount = minor_units(invoice.amount, code) — the amount converted to the currency's minor units (×100, or ×1 for zero-decimal currencies like JPY, KRW, VND) using ROUND_HALF_UP. product_data.name = "WealthFlow {invoice.plan.name}".

4. Customer email: If the user object has an email, it adds customer_email so Stripe pre-fills the payment page.

5. Call & result: It posts via _stripe_http with Bearer auth (15s timeout). On any error, or a response missing 'id' or 'url', it raises GatewayError. Otherwise it returns {"reference": session id, "redirect_url": session url} for the app to send the customer to.

Note (per the module docstring): this path is not exercised against the live Stripe API in the sandbox; verify end-to-end with Stripe test keys.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 4902, out 575
