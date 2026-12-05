# Task 20261116-112807-explain-what-the-function-mani
Goal: Explain what the function `manifest_view` in `core/views/pwa_views.py` does and when it is called. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
manifest_view (core/views/pwa_views.py:31) is a GET-only Django view that serves the site's Web App Manifest. It builds a JSON dict describing the WealthFlow PWA — name/short_name, id and start_url '/', scope '/', display 'standalone', background/theme color #0a0f1e, categories ['finance','productivity'] — plus three icons (192x192, 512x512 'any', and a 512x512 'maskable' icon) resolved via static(). It returns a JsonResponse with content_type 'application/manifest+json' and Cache-Control: no-cache. It is routed at /manifest.webmanifest (core/urls/pwa_urls.py:5) and is public (no auth) because the browser fetches it without a session. It is called when a browser loads a page that references the manifest — templates/index.html:8 and templates/authentication/login.html:8 include <link rel="manifest" href="/manifest.webmanifest"> — and the browser requests it to enable installability and show app metadata (icons, display mode, theme).

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 12582, out 375
