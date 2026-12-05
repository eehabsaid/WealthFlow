# Arabic numbers & months localization — completion report

## What was done
Display-only Arabic-Indic digit + month-name localization. No logic, data, auth, or
other-language behavior changed.

### Frontend (45 JS files, display-only)
- Shared helpers in `static/js/app/formatting.js`: `isArabicUI()`, `localizeDigits()`,
  `toWesternDigits()`, `fmtNum()`, `fmtPct()`, `getNumberLocale()`.
- All display `.toFixed`/`toLocaleString("en-US")`/raw `%` sites routed through the
  helpers; calc/input/payload sites left untouched.
- Income tab locale `nu-latn` -> `nu-arab`; salary month option labels translated
  (value stays English); date formatter localizes day/month/year.

### Backend
- `core/utils/number_format.py` (new): `localize_digits`, `to_western_digits`,
  `fmt_number`, `fmt_pct`, `ui_lang`, `is_arabic`.
- `core/utils/date_formatter.py`: Arabic day/year/time digits (other langs unchanged).
- `ai/services/query_engine/labels.py`: Arabic month year in Arabic digits (self-contained,
  no core import — AI layer must stay independent of core).
- `core/reports/income_export/excel_style.py` + `excel.py`: `set_arabic()` toggle; numeric
  cells get `[$-2000401]` locale tag so Excel shows ١٢٣ while the stored value stays a number.
- `ai/views/ai_chat/ai_chat_core_views/answer_digits.py` (new): `localize_answer(text, lang)` —
  Arabic only; skips fenced code, inline code and URLs; localizes the rest.
- `ai/views/ai_chat/.../response_finalizer.py`: localizes ONLY the model's free-text answers
  (`localize_answer`), not instant query-engine answers. Instant answers keep their Western-digit
  contract (the display layer localizes them); `test_all_languages_show_the_same_numbers` and the
  other instant-answer tests assert that and must stay green.

## Tests
- New: `core/tests/test_number_format_ar.py` (helper, answer localizer, Excel toggle, AI month label).
- Updated: `core/tests/system/test_system_utilities.py` (Arabic date expects ٠١٢٣٤٥٦٧٨٩).
- Updated: `core/tests/design_system/test_ui_consistency.py` (certificate rate cell uses localizeDigits + %).
- All pass. Income-export suite (8) passes. AI-independence test passes.

## Validation
- `manage.py check`: clean.
- pyflakes on all changed .py: clean.
- `npm run lint:format` (Prettier): clean. `npm run lint:js` (ESLint): clean.
- Excel verified in a real .xlsx: money cell `[$-2000401][$EGP]\ #,##0.00_-` value 123456.78 (float).

## Not run / notes
- Full E2E UI browser suite not run in this session (requires the live server + browser); the
  change is display-only and covered by the unit/design tests above.
- 19 pre-existing test ERRORs in `core.tests.ai_pack.from_ai.coding.*` are a git-sandbox
  permission issue (`git init` -> WinError 5), unrelated to this change.
- `test_thousands_of_expenses_answered_fast_and_exact` is a timing-sensitive volume test; passes
  in isolation, flaky under parallel load.

## Compliance close-out (2026-12-04) — AGENTS.md gaps closed
The work above was committed as `dc6fbf69`. This close-out verifies compliance and adds the
missing E2E coverage. No logic/data/auth change; production `db.sqlite3` verified untouched.

### E2E UI coverage (AGENTS.md: "Update the E2E UI test suite for UI changes")
- New module `tests/modules/arabic_digits.py`: in the real browser, asserts (a) Arabic UI ->
  Balance money KPIs use Arabic-Indic digits (no Western digits) and (b) English UI -> Western
  digits (no Arabic-Indic digits). Registered in `scripts/e2e_module_dispatch.py` and
  `scripts/test_ui_human_full_e2e.py` (module choices + full-suite order).
- Verified by a SINGLE-MODULE run (`--mode=module --module=arabic_digits`), NOT the full suite:
  **3/3 steps PASS, 0 failed, production DB verified untouched.**

### Validators (AGENTS.md validation list)
- `npm run validate` (ESLint + Stylelint/CSS + HTMLHint/HTML + Prettier): **all clean**.
- `pyright` on the new/changed logic files: **0 errors, 0 warnings** (project has pyrightconfig.json).
- `pyflakes` on all 10 changed `.py` files: **clean**. (Whole-repo `pyflakes .` scans the venv and
  times out; the changed files are confirmed clean.)
- `npm audit`: **0 production vulnerabilities**; 9 dev-only (build tooling, incl. source-map-js) —
  not fixed (would change dev deps; needs approval).
- `black`/`isort`: the project has **no** black/isort config and is not black/isort-clean overall
  (unrelated files also "would be reformatted"), so I did **not** reformat — that would be an
  unrelated large diff. `djLint` is not installed (not installed without approval).

### Documentation (AGENTS.md: "Update Settings > Documentation")
- The change is Arabic-only; English rendering is unchanged (`getNumberLocale()` returns `en-US`
  for non-Arabic). Doc-coverage audit `ai/doc_engine/tests/verify_all_inventory_coverage.py`:
  **PASSED — 100% valid & visible screenshots (180 PNGs)**. No doc change required.

### Git
- `git fetch`: local `main` in sync with `origin/main` (0 ahead, 0 behind). No commit/push by me.
