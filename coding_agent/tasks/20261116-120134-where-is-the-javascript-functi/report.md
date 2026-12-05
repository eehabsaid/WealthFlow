# Task 20261116-120134-where-is-the-javascript-functi
Goal: Where is the JavaScript function `buildRealEstateModalHtml` (defined in `static/js/fixed_assets/asset_detail_view/modal_shell.js`) used? List the files, scripts and templates, and say what each one does with it. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
buildRealEstateModalHtml is defined in static/js/fixed_assets/asset_detail_view/modal_shell.js (line 12) and is used in exactly one place: static/js/fixed_assets/asset_detail_view/entry.js, line 110. In entry.js, after the asset-detail code builds a context object (asset, photos, renovations, furniture, valuation history, mortgage, rental, etc.) and confirms the asset is a real-estate type via isRealEstateAssetType(), it calls const html = buildRealEstateModalHtml(ctx) and passes the resulting HTML string to showModal(html), then applies translations and wires up the photo gallery and Leaflet map. Loading order comes from templates/partials/scripts/07_fixed_assets.html, which includes modal_shell.js (line 76) immediately before entry.js (line 77), so the function is globally available when entry.js runs. No other files, scripts or templates reference it.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 11903, out 404
