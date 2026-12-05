# Task 20261116-122218-what-does-the-javascript-funct
Goal: What does the JavaScript function `applyTranslations` in `static/js/i18n/apply_translations.js` do? Explain it from the code. Answer only; do not plan or change anything.
Status: ANSWERED

## Answer (no file changes were made)
applyTranslations(container = document) is the DOM binder for the app's i18n system. If the translation table `_t` is not loaded it returns immediately. Otherwise, within the given container (default: the whole document) it does the following, in order:

1. **Static text (`[data-i18n]`)** — replaces each element's `textContent` with `_t[key]`, skipping keys that are missing or translate to an empty string (so it never overwrites visible text with nothing).
2. **Dynamic template text (`[data-i18n-key]`)** — looks up `_t[key]` and substitutes `{placeholder}` tokens. Params come from a JSON `data-i18n-params` attribute (parsed via `parseI18nParams`, which also tries a `decodeURIComponent`'d candidate) plus convenience attributes `data-gold-amount`, `data-cash-amount`, `data-certificate-amount`, `data-days-left` (mapped to `gold_amount`, `cash_amount`, `certificate_amount`, `days_left`). `applyTemplateParams` does the `{name}` → value replacement, and `formatTemplateValue` chooses the number formatter by parameter name: integer formatting (`fmtInt`) for names matching days/count/month/year/week, plain `fmt` for ratio/trend/signal/gap/coverage/pct, otherwise `fmtpresent`; non-numeric values are inserted as strings.
3. **HTML-allowed template text (`[data-i18n-html-key]`)** — same lookup and param substitution, but writes the result with `el.innerHTML` instead of `textContent` (so markup in the translation is rendered).
4. **Prefix-based keys (`[data-i18n-prefix]` + `[data-i18n-value]`)** — concatenates prefix and raw value into a key (e.g. a payment-method code) and shows `_t[combined]`; if there's no value it shows "—", and if no translation exists it falls back to a humanized version of the raw value (underscores → spaces, words capitalized).
5. **Attributes** — `[data-i18n-placeholder]` sets the element's `placeholder` and `[data-i18n-title]` sets its `title` from the translation table.
6. **Dates** — elements with class `.local-date-field` get `textContent = formatDate(raw)` where `raw` is `data-expiry`, `data-date`, or `data-value`.
7. **Numbers** — elements with classes `.num-fmt`, `.num-fmtpresent`, `.num-fmtint`, `.num-fmtRate` render their `data-value` with `fmt`, `fmtpresent`, `fmtInt`, or `fmtRate` respectively.

Finally, if `initCollapsibleTables` exists it is called so tables rendered since the last call get their collapsible behaviour.

In short: it walks a DOM subtree and localizes all marked-up text, placeholders, titles, dates and numbers from the `_t` translation dictionary, with placeholder templating and locale-aware number/date formatting.

## Work done

## Files changed (exact state)
- none

## Verification
Not applicable: no files were changed.

## Not run / open issues
- Browser E2E, real model quality and anything not listed above as PASSED were not verified by this run.

Tokens (as reported by the provider): in 6929, out 766
