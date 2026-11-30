"""Phase 5: Budget history: the month selector and the per-period table render, and changing the month reloads them."""

from datetime import date


def test_budget_history(context, reporter, screenshot_logger):
    page = context.page
    try:
        context.goto_route("#budgets")
        page.wait_for_selector("#budgetHistoryMonth", timeout=8000)
        options = page.eval_on_selector_all("#budgetHistoryMonth option", "els => els.map(e => e.value)")
        current = date.today().strftime("%Y-%m")
        shot = screenshot_logger.capture(page, "budgets", "history", "budget_history", "view", "ok")
        reporter.add_step(
            "Budget history section renders", "Budgets", "PASS" if current in options else "FAIL",
            f"Month options: {', '.join(options) or 'none'} (current month {current} listed: {current in options}).",
            screenshot_path=shot,
        )
        if len(options) > 1:
            target = options[1]
            page.select_option("#budgetHistoryMonth", target)
            page.wait_for_timeout(800)
            selected = page.eval_on_selector("#budgetHistoryMonth", "el => el.value")
            body = page.query_selector("#budgetHistory")
            loaded = selected == target and body is not None and body.is_visible()
            shot2 = screenshot_logger.capture(page, "budgets", "history", "budget_history_month", "change", "ok")
            reporter.add_step(
                "Budget history month change", "Budgets", "PASS" if loaded else "FAIL",
                f"Selected {selected} after choosing {target}.", screenshot_path=shot2,
            )
        reporter.tabs_visited.add("Budgets -> budget-history")
    except Exception as ex:
        shot_err = screenshot_logger.capture(page, "budgets", "history", "error", "fail", "fail")
        reporter.add_step("Budget history test", "Budgets", "FAIL", f"Exception: {ex}", screenshot_path=shot_err)
