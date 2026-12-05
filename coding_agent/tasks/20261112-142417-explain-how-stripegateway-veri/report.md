# Task 20261112-142417-explain-how-stripegateway-veri
Goal: Explain how StripeGateway.verify_webhook validates a webhook signature.
Status: ANSWERED

## Answer (no file changes were made)
StripeGateway.verify_webhook (core/services/billing/stripe_gateway.py:112-130) validates a Stripe webhook like this:
1. It fetches the webhook secret from AppSettings via get_config() (Fernet-decrypted `stripe_webhook_secret`). If the secret or the signature header is missing/empty it returns False immediately.
2. It parses the Stripe-Signature header as comma-separated key=value pairs and collects the `t` (timestamp) and `v1` (HMAC) components. If either is absent, or the timestamp is not an integer, it returns False.
3. It checks replay tolerance: the absolute difference between the current time (or the injected `now`) and the timestamp must be within SIGNATURE_TOLERANCE_SECONDS (300); older/newer events are rejected.
4. It computes the expected signature as the hex HMAC-SHA256 of `"<timestamp>." + raw body` using the webhook secret as the key.
5. It compares the expected digest against each `v1` value using hmac.compare_digest (constant-time) and returns True if any matches, False otherwise.
Behavior is covered by core/tests/billing/test_stripe_gateway.py::test_signature_verification (valid sig, wrong secret, tampered body, out-of-tolerance timestamp, empty header, malformed header).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 10925, out 399
