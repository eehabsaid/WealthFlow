"use strict";
window.SP = window.SP || {};

// ── Requirement 4: Enhanced KPI Cards with Visual Change Indicators ───────

window.SP.buildDashboardPaneHtml = function () {
  const base = window.SP.state.scenarioPlannerData?.baseline || {};
  const scList = window.SP.state.scenarioPlannerData?.scenarios || [];
  const activeSc =
    scList.find((s) => s.id === window.SP.state.activeScenarioId) || scList[0] || base;

  // Deltas vs Baseline
  const nwVal = faNumOrNull(activeSc.net_worth_12m);
  const nwBase = faNumOrNull(base.net_worth_12m);
  const nwDelta = nwVal - nwBase;

  const flowVal = faNumOrNull(activeSc.monthly_cash_flow);
  const flowBase = faNumOrNull(base.monthly_cash_flow);
  const flowDelta = flowVal - flowBase;

  const debtVal = faNumOrNull(activeSc.total_debt);
  const debtBase = faNumOrNull(base.total_debt);
  const debtDelta = debtVal - debtBase;

  const covVal = activeSc.cash_coverage_months;
  const covBase = base.cash_coverage_months;
  const covDelta = covVal !== null && covBase !== null ? covVal - covBase : 0;

  const retireObj = activeSc.retirement_readiness || {};
  const readinessPct = faNumOrNull(retireObj.readiness_pct);
  const baseReadiness = faNumOrNull(base.retirement_readiness?.readiness_pct);
  const readinessDelta = readinessPct - baseReadiness;

  function _renderKpiBadge(delta, isInverse = false) {
    if (delta === 0 || isNaN(delta)) {
      return `<span class="badge bg-secondary extra-small"><i class="bi bi-dash"></i> <span data-i18n="scenario_planner_baseline_name"></span></span>`;
    }
    const isGood = isInverse ? delta < 0 : delta > 0;
    const colorClass = isGood ? "bg-success text-white" : "bg-danger text-white";
    const icon = isGood ? "bi-arrow-up-right" : "bi-arrow-down-right";
    const sign = delta > 0 ? "+" : "";
    return `<span class="badge ${colorClass} extra-small"><i class="bi ${icon}"></i> ${sign}${typeof delta === "number" ? fmtNum(delta, 1) : delta}</span>`;
  }

  function _compactMoney(val) {
    const full = window.SP.money(val);
    const abs = Math.abs(val || 0);
    const compact =
      abs >= 1000000
        ? fmtNum(val / 1000000, 2) + "M"
        : abs >= 1000
          ? fmtNum(val / 1000, 1) + "K"
          : full;
    return `<span title="${full}" style="white-space:nowrap;">${compact}</span>`;
  }

  return `
      <div class="d-flex flex-column gap-4">
        ${window.SP.noticesHtml(activeSc.notices)}
        <!-- Requirement 4: Enhanced KPI Cards with Visual Change Indicators -->
        <div class="row row-cols-1 row-cols-sm-2 row-cols-lg-3 row-cols-xxl-5 g-3">
          <div class="col">
            <div class="card border-0 p-3 h-100" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <div class="d-flex align-items-center justify-content-between flex-wrap gap-1">
                <div class="extra-small text-muted fw-bold uppercase" data-i18n="scenario_planner_kpi_networth">Net Worth (12m)</div>
                ${_renderKpiBadge(nwDelta)}
              </div>
              <div class="fs-5 fw-bold mt-2" style="color:var(--text-primary); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${_compactMoney(nwVal)}</div>
              <div class="extra-small text-muted mt-1" style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;"><span data-i18n="scenario_planner_baseline_name"></span>: ${_compactMoney(nwBase)}</div>
            </div>
          </div>
          <div class="col">
            <div class="card border-0 p-3 h-100" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <div class="d-flex align-items-center justify-content-between flex-wrap gap-1">
                <div class="extra-small text-muted fw-bold uppercase" data-i18n="scenario_planner_kpi_cashflow">Monthly Cash Flow</div>
                ${_renderKpiBadge(flowDelta)}
              </div>
              <div class="fs-5 fw-bold mt-2 text-nowrap" style="color:var(--text-primary);">${window.SP.money(flowVal)}</div>
              <div class="extra-small text-muted mt-1 text-nowrap"><span data-i18n="scenario_planner_baseline_name"></span>: ${window.SP.money(flowBase)}</div>
            </div>
          </div>
          <div class="col">
            <div class="card border-0 p-3 h-100" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <div class="d-flex align-items-center justify-content-between flex-wrap gap-1">
                <div class="extra-small text-muted fw-bold uppercase" data-i18n="scenario_planner_kpi_debt">Total Debt</div>
                ${_renderKpiBadge(debtDelta, true)}
              </div>
              <div class="fs-5 fw-bold mt-2 text-nowrap" style="color:var(--text-primary);">${window.SP.money(debtVal)}</div>
              <div class="extra-small text-muted mt-1 text-nowrap"><span data-i18n="scenario_planner_baseline_name"></span>: ${window.SP.money(debtBase)}</div>
            </div>
          </div>
          <div class="col">
            <div class="card border-0 p-3 h-100" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <div class="d-flex align-items-center justify-content-between flex-wrap gap-1">
                <div class="extra-small text-muted fw-bold uppercase" data-i18n="scenario_planner_kpi_coverage">Cash Coverage</div>
                ${_renderKpiBadge(covDelta)}
              </div>
              <div class="fs-5 fw-bold mt-2 text-nowrap" style="color:var(--text-primary);">${covVal !== null && covVal !== undefined ? covVal + " mo" : "-"}</div>
              <div class="extra-small text-muted mt-1 text-nowrap"><span data-i18n="scenario_planner_baseline_name"></span>: ${covBase ?? "-"} mo</div>
            </div>
          </div>
          <div class="col">
            <div class="card border-0 p-3 h-100" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <div class="d-flex align-items-center justify-content-between flex-wrap gap-1">
                <div class="extra-small text-muted fw-bold uppercase" data-i18n="scenario_planner_kpi_readiness">Retirement Readiness</div>
                ${_renderKpiBadge(readinessDelta)}
              </div>
              <div class="fs-5 fw-bold mt-2 text-nowrap" style="color:var(--text-primary);">${fmtPct(readinessPct)}</div>
              <div class="extra-small text-muted mt-1 text-nowrap"><span data-i18n="scenario_planner_baseline_name"></span>: ${fmtPct(baseReadiness)}</div>
            </div>
          </div>
        </div>

        <!-- MULTI-SERIES CHART CARD (Requirement 3) -->
        <div class="card border-0 p-3 p-sm-4" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
          <h5 class="fw-bold mb-3" style="color:var(--text-primary);" data-i18n="scenario_planner_chart_title">Net Worth Trajectory Comparison</h5>
          <div style="height:320px; position:relative;">
            <canvas id="scenarioPlannerChart"></canvas>
          </div>
        </div>
      </div>
    `;
};
