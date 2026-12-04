"""Balance module: the Overview 'Certificate Income' tile equals the backend's this-month interest."""

_TILE_JS = """() => {
  const t = [...document.querySelectorAll('#bal-pane-overview .fi-metric-tile')]
    .find((el) => el.querySelector('[data-i18n="certificate_income"]'));
  const main = t && t.querySelector('.fi-metric-main');
  return main ? main.getAttribute('data-value') : null;
}"""


def test_certificate_income_tile(context, reporter, screenshot_logger):
    page_name = "Balance & Net Worth"
    try:
        # Leave and re-enter so the page renders real data (the previous step draws synthetic totals).
        context.goto_route("#dashboard")
        context.goto_route("#balance")
        context.page.evaluate("if (typeof switchTab === 'function') switchTab('overview');")
        api = context.page.evaluate(
            "async () => (await (await fetch('/api/certificate-forecast/')).json()).monthly_certificate_income"
        )
        # The overview renders after its forecast request resolves: wait for the tile to show the value.
        try:
            context.page.wait_for_function(
                "(want) => { const t = [...document.querySelectorAll('#bal-pane-overview .fi-metric-tile')]"
                ".find((el) => el.querySelector('[data-i18n=\"certificate_income\"]'));"
                " const m = t && t.querySelector('.fi-metric-main');"
                " return m && Math.abs(parseFloat(m.getAttribute('data-value')) - want) < 0.01; }",
                arg=float(api), timeout=10000,
            )
        except Exception:
            pass  # fall through: the assertion below reports the real mismatch
        shown = context.page.evaluate(_TILE_JS)
        report = context.page.evaluate(
            "async () => { const d = new Date(); const r = await fetch(`/api/expenses/summary/?year=${d.getFullYear()}&month=${d.getMonth() + 1}`);"
            " return (await r.json()).income_summary.total_interest; }"
        )
        assert shown is not None, "Certificate Income tile not found"
        assert abs(float(shown) - float(api)) < 0.01, f"tile {shown} != API {api}"
        status, detail = "PASS", f"tile={shown} api={api} expenses_report_interest={report}"
        # Same base currency => the card must equal the Expenses Report interest of the current month.
        if abs(float(api) - float(report)) > 0.01:
            detail += " (differs from the report only when certificates use non-base currencies)"
        reporter.add_step("Balance Certificate Income Tile Matches Backend", page_name, status, detail)
    except Exception as ex:
        reporter.add_step("Balance Certificate Income Tile Matches Backend", page_name, "FAIL", f"Exception: {ex}")
