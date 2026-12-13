"use strict";
window.SP = window.SP || {};

// ── Requirement 3: Scrollable N-Scenario Comparison Table ─────────────────

window.SP.buildComparePaneHtml = function () {
  const base = window.SP.state.scenarioPlannerData?.baseline || {};
  const scenarios = window.SP.state.scenarioPlannerData?.scenarios || [];

  return `
      <div class="card border-0 p-4" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
        <h5 class="fw-bold mb-3" style="color:var(--text-primary);" data-i18n="scenario_planner_compare_title">Side-by-Side N-Scenario Comparison</h5>

        <!-- Requirement 3: Scrollable N-scenario table -->
        <div style="overflow-x:auto;">
          <table class="table table-dark table-borderless align-middle m-0" style="background:transparent;">
            <thead>
              <tr class="border-bottom border-secondary">
                <th style="color:var(--text-muted); font-size:12px;" data-i18n="scenario_planner_metric_header">Metric</th>
                <th style="color:var(--text-muted); font-size:12px;" data-i18n="scenario_planner_baseline_name"></th>
                ${scenarios.map((sc) => `<th style="color:var(--accent-primary); font-size:12px;">${wfEsc(window.SP.name(sc))}</th>`).join("")}
              </tr>
            </thead>
            <tbody>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_nw">Net Worth (12m)</td>
                <td class="fw-bold scenario-text-primary">${window.SP.money(base.net_worth_12m)}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${window.SP.money(sc.net_worth_12m)}</td>`).join("")}
              </tr>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_cashflow">Monthly Cash Flow</td>
                <td class="fw-bold scenario-text-primary">${window.SP.money(base.monthly_cash_flow)}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${window.SP.money(sc.monthly_cash_flow)}</td>`).join("")}
              </tr>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_debt">Total Debt</td>
                <td class="fw-bold scenario-text-primary">${window.SP.money(base.total_debt)}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${window.SP.money(sc.total_debt)}</td>`).join("")}
              </tr>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_coverage">Cash Coverage (months)</td>
                <td class="fw-bold scenario-text-primary">${base.cash_coverage_months ?? "-"}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${sc.cash_coverage_months ?? "-"}</td>`).join("")}
              </tr>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_risk">Risk Score</td>
                <td class="fw-bold scenario-text-primary">${base.risk_score}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${sc.risk_score}</td>`).join("")}
              </tr>
              <tr class="border-bottom border-secondary border-opacity-10">
                <td class="fw-semibold text-secondary" data-i18n="scenario_planner_metric_readiness">Retirement Readiness</td>
                <td class="fw-bold scenario-text-primary">${fmtPct(base.retirement_readiness?.readiness_pct ?? 0)}</td>
                ${scenarios.map((sc) => `<td class="fw-bold scenario-text-primary">${fmtPct(sc.retirement_readiness?.readiness_pct ?? 0)}</td>`).join("")}
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
};

// ── Requirement 5: Actionable Insights with Financial Impact & Alternatives

window.SP.buildInsightsPaneHtml = function () {
  const scenarios = window.SP.state.scenarioPlannerData?.scenarios || [];
  if (scenarios.length === 0) {
    return `
        <div class="alert alert-info" data-i18n="scenario_planner_insights_no_scenarios">
          Select or compare at least one scenario to generate financial insights.
        </div>
      `;
  }

  return `
      <div class="d-flex flex-column gap-3">
        ${scenarios
          .map((sc) => {
            const insights = sc.insights || [];
            return `
            <div class="card border-0 p-4" style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:12px;">
              <h6 class="fw-bold mb-3" style="color:var(--text-primary);">${wfEsc(window.SP.name(sc))} — <span data-i18n="scenario_planner_insights_title_suffix"></span></h6>
              <div class="d-flex flex-column gap-3">
                ${insights
                  .map(
                    (ins) => `
                  <div class="p-3 rounded d-flex align-items-start gap-3" style="background:var(--bg-tertiary); border:1px solid var(--border-color); border-radius:10px;">
                    <i class="bi ${ins.severity === "good" ? "bi-check-circle-fill text-success" : ins.severity === "bad" ? "bi-exclamation-octagon-fill text-danger" : "bi-exclamation-triangle-fill text-warning"} fs-4 mt-1"></i>
                    <div class="w-100">
                      <div class="fw-bold small scenario-text-primary mb-1" data-i18n="${ins.title_key}">${ins.title_key}</div>
                      <div class="extra-small text-muted mb-2" data-i18n="${ins.body_key}">${ins.body_key}</div>

                      <!-- Structured Impact, Action, and Alternative -->
                      <div class="p-2 rounded bg-dark bg-opacity-50 border border-secondary border-opacity-25 d-flex flex-column gap-1">
                        ${ins.impact_key ? `<div class="extra-small text-info"><strong><i class="bi bi-pie-chart-fill me-1"></i><span data-i18n="scenario_planner_insight_label_impact"></span>:</strong> ${wfEsc(window.SP.fmt(ins.impact_key, ins.params || {}))}</div>` : ""}
                        ${ins.action_key ? `<div class="extra-small text-primary"><strong><i class="bi bi-lightning-charge-fill me-1"></i><span data-i18n="scenario_planner_insight_label_action"></span>:</strong> ${wfEsc(window.SP.fmt(ins.action_key, ins.params || {}))}</div>` : ""}
                        ${ins.alternative_key ? `<div class="extra-small text-warning"><strong><i class="bi bi-arrow-repeat me-1"></i><span data-i18n="scenario_planner_insight_label_alternative"></span>:</strong> ${wfEsc(window.SP.fmt(ins.alternative_key, ins.params || {}))}</div>` : ""}
                      </div>
                    </div>
                  </div>
                `
                  )
                  .join("")}
              </div>
            </div>
          `;
          })
          .join("")}
      </div>
    `;
};
