"""
Financial Advisor — real quality checks (not just "switch tab and pass").

Per tab: no NaN/undefined/null/raw i18n keys, no horizontal overflow, non-zero charts,
money values never wrapped, the shared Data basis strip filled.
Across tabs: one expense baseline and one liquid-assets number everywhere, Overview goals
equal the Goal tab, Overview risk equals the Risk tab.
"""

_TAB_CHECK_JS = """() => {
  const pane = document.querySelector('#financialAdvisorTabsContent .tab-pane.active');
  if (!pane) return {error: 'no active pane'};
  const text = pane.innerText || '';
  const bad = (text.match(/\\b(NaN|undefined|null)\\b/g) || []).slice(0, 5);
  const rawKeys = (text.match(/\\b[a-z]+(?:_[a-z0-9]+){2,}\\b/g) || []).slice(0, 5);
  const doc = document.documentElement;
  const overflowX = doc.scrollWidth - window.innerWidth;
  const canvases = [...pane.querySelectorAll('canvas')].filter(c => c.offsetParent !== null);
  const emptyCanvases = canvases.filter(c => c.clientWidth === 0 || c.clientHeight === 0).length;
  const wrapped = [...pane.querySelectorAll('.wf-money, .asset-summary-value, .portfolio-allocation-value, .portfolio-allocation-pct, .overview-kpi-value')]
    .filter(el => el.offsetParent !== null && /\\d/.test(el.textContent))
    .filter(el => {
      const range = document.createRange();
      range.selectNodeContents(el);
      return new Set([...range.getClientRects()].map(r => Math.round(r.top))).size > 1;
    }).map(el => el.textContent.trim()).slice(0, 5);
  const probe = document.createElement('canvas').getContext('2d');
  const clipped = [...pane.querySelectorAll('input[placeholder], select')]
    .filter(el => el.offsetParent !== null && el.clientWidth > 0 && el.style.width !== 'auto')  // width:auto selects are sized by the browser
    .filter(el => {
      const cs = getComputedStyle(el);
      probe.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
      const label = el.tagName === 'SELECT' ? (el.selectedOptions[0] || {}).textContent : el.placeholder;
      const room = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - (el.tagName === 'SELECT' ? 24 : 0);
      return !!label && probe.measureText(label.trim()).width > room + 1;
    }).map(el => `${el.id || el.className}: ${(el.tagName === 'SELECT' ? el.selectedOptions[0].textContent : el.placeholder).trim()} (box ${el.clientWidth}px)`).slice(0, 5);
  const strip = document.getElementById('faDataBasis');
  const values = strip ? strip.querySelectorAll('.fa-data-basis-value').length : 0;
  return {bad, rawKeys, overflowX, canvases: canvases.length, emptyCanvases, wrapped, clipped, dataBasisValues: values};
}"""

_CROSS_TAB_JS = """async () => {
  const get = async (u) => (await fetch(u)).json();
  const [basis, overview, goals, risk, optimizer, cash] = await Promise.all([
    get('/api/financial-advisor/data-basis/'), get('/api/financial-advisor/overview/'),
    get('/api/financial-advisor/goal-planning/'), get('/api/financial-advisor/risk-analysis/'),
    get('/api/financial-advisor/portfolio-optimizer/'), get('/api/financial-advisor/cash-flow-forecast/')]);
  return {
    baseline: basis.monthly_expenses.amount,
    optimizerBaseline: optimizer.expense_baseline.avg_monthly_expenses,
    cashFlowSpending: cash.summary.estimated_monthly_spending,
    overviewGoals: [overview.goals.total, overview.goals.on_track, overview.goals.delayed],
    goalTab: [goals.summary.total_goals, goals.summary.on_track_goals, goals.summary.at_risk_goals],
    overviewRisk: overview.risk.has_data ? [overview.risk.score, overview.risk.level_key] : null,
    riskTab: [risk.risk_score.score, risk.risk_score.level_key],
    coverage: [basis.emergency_fund_months, overview.kpis.emergency_months, optimizer.expense_baseline.emergency_fund_months],
    liquid: [basis.liquid_assets.amount, overview.kpis.liquid_assets],
    alertTitles: (overview.alerts || []).map(a => a.title_key),
    goldAssets: overview.kpis ? overview.kpis.gold_assets : overview.gold_assets,
    goldAssetsPct: overview.kpis ? overview.kpis.gold_assets_pct : overview.gold_assets_pct,
    goldCard: !!document.querySelector('[data-i18n="overview_kpi_gold_assets"]'),
  };
}"""


_DIVIDER_JS = """(tabId) => {
  const tab = document.getElementById('fa-tab-' + tabId);
  if (!tab) return false;
  bootstrap.Tab.getOrCreateInstance(tab).show();
  const shell = document.getElementById('financialAdvisorTabs').closest('.wf-tabs-shell');
  const own = getComputedStyle(shell, '::before').height === '1px';
  const extra = [...document.querySelectorAll('#fa-pane-' + tabId + ' .portfolio-card')]
    .filter(el => getComputedStyle(el, '::before').height === '1px').length;
  return own && extra === 0;
}"""


def run_divider_check(context, reporter, tab_id, tab_label):
    ok = context.page.evaluate(_DIVIDER_JS, tab_id)
    reporter.add_step(f"One divider below page title: {tab_label}", "Financial Advisor",
                      "PASS" if ok else "FAIL", f"divider={ok}")


_TABBED_PAGES = ("balance", "employment", "fixed-assets", "settings", "reports", "advanced-reports")

_PAGE_DIVIDER_JS = """() => {
  const shell = [...document.querySelectorAll('#main-content .wf-tabs-shell')].find(el => el.offsetParent);
  if (!shell) return false;
  const labelled = shell.previousElementSibling?.classList.contains('employment-section-label');
  const line = getComputedStyle(labelled ? shell.parentElement : shell, '::before');
  const lines = [...document.querySelectorAll('#main-content *')].filter(el => el.offsetParent &&
    getComputedStyle(el, '::before').backgroundImage.includes('gradient') &&
    getComputedStyle(el, '::before').height === '1px' && getComputedStyle(el, '::before').display !== 'none' && !el.matches('.kpi-card, [si-modern-card]'));
  return line.height === '1px' && line.backgroundImage.includes('gradient') && lines.length === 1;
}"""


def run_page_divider_checks(context, reporter):
    for page in _TABBED_PAGES:
        context.goto_route("#" + page)
        context.page.wait_for_timeout(1200)
        ok = context.page.evaluate(_PAGE_DIVIDER_JS)
        reporter.add_step(f"Divider below page title: {page}", "Financial Advisor",
                          "PASS" if ok else "FAIL", f"divider={ok}")


def run_tab_quality_checks(context, reporter, tab_id, tab_label):
    res = context.page.evaluate(_TAB_CHECK_JS)
    problems = []
    if res.get("error"):
        problems.append(res["error"])
    else:
        if res["clipped"]:
            problems.append(f"clipped controls/labels: {res['clipped']}")
        if res["bad"]:
            problems.append(f"NaN/undefined/null text: {res['bad']}")
        if res["rawKeys"]:
            problems.append(f"raw i18n keys: {res['rawKeys']}")
        if res["overflowX"] > 1:
            problems.append(f"horizontal overflow {res['overflowX']}px")
        if res["emptyCanvases"]:
            problems.append(f"{res['emptyCanvases']} chart(s) with zero size")
        if res["wrapped"]:
            problems.append(f"wrapped money values: {res['wrapped']}")
        if res["dataBasisValues"] < 2:
            problems.append("Data basis strip is empty")
    reporter.add_step(
        f"Financial Advisor quality: {tab_label}",
        "Financial Advisor",
        "FAIL" if problems else "PASS",
        "; ".join(problems) or f"clean ({res.get('canvases', 0)} charts)",
    )


def run_cross_tab_checks(context, reporter):
    res = context.page.evaluate(_CROSS_TAB_JS)
    problems = []
    if not (res["baseline"] == res["optimizerBaseline"] == res["cashFlowSpending"]):
        problems.append(
            f"expense baseline differs: {res['baseline']} / {res['optimizerBaseline']} / {res['cashFlowSpending']}"
        )
    if res["overviewGoals"] != res["goalTab"]:
        problems.append(
            f"Overview goals {res['overviewGoals']} != Goal tab {res['goalTab']}"
        )
    if res["overviewRisk"] is not None and res["overviewRisk"] != res["riskTab"]:
        problems.append(
            f"Overview risk {res['overviewRisk']} != Risk tab {res['riskTab']}"
        )
    if len(set(res["coverage"])) != 1:
        problems.append(f"coverage months differ across tabs: {res['coverage']}")
    if res["liquid"][0] != res["liquid"][1]:
        problems.append(f"Overview liquid assets {res['liquid'][1]} != Data basis {res['liquid'][0]}")
    if any(key.startswith("overview_alert_spending_increased") for key in res["alertTitles"]):
        problems.append("old 'spending up vs last month' alert is still sent")
    if not res["goldCard"]:
        problems.append("Overview gold KPI card missing")
    if res["goldAssets"] is None or res["goldAssetsPct"] is None:
        problems.append(
            f"Overview gold payload incomplete: {res['goldAssets']}/{res['goldAssetsPct']}"
        )
    reporter.add_step(
        "Financial Advisor cross-tab consistency",
        "Financial Advisor",
        "FAIL" if problems else "PASS",
        "; ".join(problems) or "same baseline, coverage months, liquid assets, goals and risk on every tab",
    )


def run_what_if_checks(context, reporter):
    state = context.page.evaluate("""() => {
      const s = document.getElementById('whatif-salary-slider');
      const spinner = document.querySelector('#whatif-spinner-slot .spinner-border');
      return {salaryDisabled: !!(s && s.disabled), spinnerIdle: !spinner};
    }""")
    api = context.page.evaluate(
        "async () => (await fetch('/api/financial-advisor/what-if-simulator/')).json()"
    )
    enabled = api["current_values"].get("salary_slider_enabled", True)
    problems = []
    if state["salaryDisabled"] == enabled:
        problems.append(
            f"salary slider disabled={state['salaryDisabled']} but salary_slider_enabled={enabled}"
        )
    if not state["spinnerIdle"]:
        problems.append("a loading spinner is still in the DOM")
    reporter.add_step(
        "What-If: salary slider state and idle spinner",
        "Financial Advisor",
        "FAIL" if problems else "PASS",
        "; ".join(problems) or "slider and spinner behave",
    )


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
