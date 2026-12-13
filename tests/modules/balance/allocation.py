"""Allocation tab: asset-class percentages are shares of gross assets, so they add up to 100."""

_SHARES_JS = """async () => {
  const data = await (await fetch('/api/balance/')).json();
  return Object.values(data.summary.allocation_percentages || {});
}"""


def test_allocation_shares(context, reporter, screenshot_logger):
    try:
        context.goto_route("#balance")
        shares = context.page.evaluate(_SHARES_JS)
        total = sum(shares)
        ok = total == 0 or abs(total - 100) < 0.1
        shot = screenshot_logger.capture(context.page, "balance", "allocation", "none", "shares", "ok")
        reporter.add_step("Allocation percentages add up to 100", "Balance & Net Worth", "PASS" if ok else "FAIL",
                          f"shares={shares} total={total:.2f}", screenshot_path=shot)
    except Exception as ex:
        reporter.add_step("Allocation percentages add up to 100", "Balance & Net Worth", "FAIL", f"Exception: {ex}")
