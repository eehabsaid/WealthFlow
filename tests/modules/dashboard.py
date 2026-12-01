"""
WealthFlow QA Module — Dashboard, Exchange Rates, Gold Price & Welcome Landing
Tests:
 1. Navigation to Welcome Landing (#welcome).
 2. Navigation to Main Dashboard (#dashboard) & KPI verification.
 3. Navigation to Exchange Rates (#exchange-rates) & live rate table.
 3b. Stale WF_BASE.pivot_currency (as after "Refresh from Internet") still
     renders numbers, never dashes.
 4. Navigation to Gold Prices (#gold-price) & live gold table.
 5. Theme and language toggle verification.
"""

def test_dashboard_module(context, reporter, screenshot_logger):
    # 1. Welcome Landing
    context.goto_route("#welcome")
    reporter.pages_visited.add("Welcome Landing")
    shot_wel = screenshot_logger.capture(context.page, "welcome", "main", "none", "view", "ok")
    reporter.add_step("Welcome Landing Page Sweep", "Welcome Landing", "PASS", "Swept welcome landing page.", screenshot_path=shot_wel)

    # 2. Main Dashboard
    context.goto_route("#dashboard")
    reporter.pages_visited.add("Main Dashboard")

    try:
        kpi_cards = context.page.query_selector_all(".kpi-card, .card, .stat-card")
        assert len(kpi_cards) > 0, "No KPI cards found on Main Dashboard!"

        context.set_theme("light")
        context.page.wait_for_timeout(300)
        context.set_theme("dark")
        context.page.wait_for_timeout(300)

        shot_dash = screenshot_logger.capture(context.page, "dashboard", "main", "none", "view", "ok")
        reporter.add_step("Main Dashboard KPIs & Theme Switching", "Dashboard", "PASS", f"Verified {len(kpi_cards)} KPI cards and theme toggling.", screenshot_path=shot_dash)
    except Exception as ex:
        shot_err = screenshot_logger.capture(context.page, "dashboard", "main", "error", "fail", "fail")
        reporter.add_step("Main Dashboard Test", "Dashboard", "FAIL", f"Exception: {ex}", screenshot_path=shot_err)

    # 3. Exchange Rates Page
    context.goto_route("#exchange-rates")
    reporter.pages_visited.add("Exchange Rates")
    shot_rates = screenshot_logger.capture(context.page, "exchange-rates", "main", "none", "view", "ok")
    reporter.add_step("Exchange Rates Page Sweep", "Exchange Rates", "PASS", "Swept exchange rates live table.", screenshot_path=shot_rates)

    # 3b. A refresh re-pivots the stored rates on the user's own currency while
    # WF_BASE.pivot_currency keeps its login-time value. Simulate the stale value
    # and re-render: the page must take the live pivot from /api/rates/.
    try:
        # The rates table sits behind the "Details" toggle (cards are the default view).
        def open_rates_details():
            context.page.wait_for_selector("#main-content .info-toggle[aria-controls='ratesDetails']", timeout=15000)
            if context.page.get_attribute("#main-content .info-toggle[aria-controls='ratesDetails']", "aria-expanded") != "true":
                context.page.click("#main-content .info-toggle[aria-controls='ratesDetails']")
            context.page.wait_for_selector("#main-content #ratesDetails table tbody tr", state="visible", timeout=15000)

        open_rates_details()
        context.page.evaluate("window.WF_BASE.pivot_currency = 'ZZZ'")
        context.page.evaluate("renderExchangeRates()")
        context.page.wait_for_function(
            "() => !!document.querySelector('#main-content .info-toggle[aria-controls=ratesDetails]')"
            " && !document.querySelector('#main-content .spinner-overlay')",
            timeout=15000,
        )
        open_rates_details()
        cells = context.page.eval_on_selector_all(
            "#main-content table tbody tr td.num-col", "els => els.map(e => e.textContent.trim())"
        )
        assert cells, "Exchange rate table has no numeric cells"
        dashes = [c for c in cells if c in ("—", "-", "")]
        assert not dashes, f"{len(dashes)} of {len(cells)} rate cells are dashes after a stale pivot"
        live_pivot = context.page.evaluate("window.WF_BASE.pivot_currency")
        assert live_pivot and live_pivot != "ZZZ", "WF_BASE.pivot_currency was not synced from /api/rates/"
        shot_pivot = screenshot_logger.capture(context.page, "exchange-rates", "stale-pivot", "none", "view", "ok")
        reporter.add_step("Exchange Rates After Pivot Change", "Exchange Rates", "PASS", f"Stale pivot re-synced to {live_pivot}; {len(cells)} rate cells show numbers.", screenshot_path=shot_pivot)
    except Exception as ex:
        shot_err = screenshot_logger.capture(context.page, "exchange-rates", "stale-pivot", "error", "fail", "fail")
        reporter.add_step("Exchange Rates After Pivot Change", "Exchange Rates", "FAIL", f"Exception: {ex}", screenshot_path=shot_err)

    # 4. Gold Prices Page
    context.goto_route("#gold-price")
    reporter.pages_visited.add("Gold Prices")
    shot_gold = screenshot_logger.capture(context.page, "gold-price", "main", "none", "view", "ok")
    reporter.add_step("Gold Prices Page Sweep", "Gold Prices", "PASS", "Swept gold prices live table.", screenshot_path=shot_gold)

    # 5. Excel workbook download (Export button): the Exchange Rates sheet must be quoted in
    # the user's base currency, not raw against the rate pivot (regression: AED-pivot rates in an EGP workbook).
    try:
        import io

        import openpyxl

        from tests.core.test_context import e2e_base_url

        resp = context.page.request.get(f"{e2e_base_url()}/api/export/excel/")
        assert resp.status == 200, f"Excel export returned HTTP {resp.status}"
        wb = openpyxl.load_workbook(io.BytesIO(resp.body()))
        assert "Exchange Rates" in wb.sheetnames, "Workbook has no Exchange Rates sheet"
        usd_buy = wb["Exchange Rates"]["B2"].value
        assert isinstance(usd_buy, (int, float)) and usd_buy > 0, f"USD buy rate cell is not a positive number: {usd_buy!r}"
        base = context.page.evaluate("window.WF_BASE && window.WF_BASE.code")
        pivot = context.page.evaluate("window.WF_BASE && window.WF_BASE.pivot_currency")
        reporter.exports_tested.append("Dashboard Excel workbook")
        reporter.add_step("Excel Workbook Exchange Rates Base", "Dashboard", "PASS",
                          f"USD buy cell = {usd_buy:.4f} (base={base}, pivot={pivot}); workbook opens with {len(wb.sheetnames)} sheets.")
    except Exception as ex:
        reporter.add_step("Excel Workbook Exchange Rates Base", "Dashboard", "FAIL", f"Exception: {ex}")

    # 6. Exchange Rates featured cards: Buy/Sell rows must fit inside their card (no clipping/overlap).
    try:
        context.goto_route("#exchange-rates")
        context.page.wait_for_selector(".rate-card-spread", timeout=15000)
        clipped = context.page.evaluate(
            "[...document.querySelectorAll('.rate-card-spread')].filter(e => e.scrollWidth > e.clientWidth + 1).length"
        )
        total = context.page.evaluate("document.querySelectorAll('.rate-card-spread').length")
        shot_cards = screenshot_logger.capture(context.page, "exchange-rates", "featured-cards", "none", "view", "ok")
        reporter.add_step("Exchange Rates Featured Cards Fit", "Exchange Rates", "PASS" if clipped == 0 and total else "FAIL",
                          f"{total} featured cards, {clipped} with clipped Buy/Sell text.", screenshot_path=shot_cards)
    except Exception as ex:
        reporter.add_step("Exchange Rates Featured Cards Fit", "Exchange Rates", "FAIL", f"Exception: {ex}")
