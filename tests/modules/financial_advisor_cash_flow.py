"""Cash Flow tab checks: the Forecast Summary is present and bad Custom Cash Projection dates answer 400."""


def run_cash_flow_layout_and_projection_checks(context, reporter):
    layout = context.page.evaluate("""() => {
      const summary = document.getElementById('cash_flow_summary_section');
      const pane = summary && summary.closest('.tab-pane');
      return {summary: !!summary, ratio: summary && pane ? summary.getBoundingClientRect().width / pane.getBoundingClientRect().width : 0};
    }""")
    bad = context.page.evaluate("""async () => {
      const status = async (q) => (await fetch('/api/financial-advisor/cash-flow-custom-projection/?' + q)).status;
      return [await status('target_date=not-a-date'), await status('target_date=2000-01-01')];
    }""")
    problems = []
    if not layout["summary"]:
        problems.append("Forecast Summary section missing")
    if any(status != 400 for status in bad):
        problems.append(f"garbage/past custom projection dates must answer 400, got {bad}")
    reporter.add_step("Cash Flow summary present and Custom Cash Projection validation", "Financial Advisor",
                      "FAIL" if problems else "PASS", "; ".join(problems) or "summary present; bad dates rejected")
