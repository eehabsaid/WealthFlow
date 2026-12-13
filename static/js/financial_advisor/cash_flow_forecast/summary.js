"use strict";
// Cash flow forecast tab — summary KPI cards, "Largest one-off events" and the Assumptions card.
// Money uses the shared no-wrap money component; text is i18n only.
// ════════════════════════════════════════════════════════════════════════════

function _cashFlowKpiCard(labelKey, valueHtml, extraHtml = "") {
  return `<div class="col-12 col-sm-6 col-lg-4">
    <div class="asset-summary-card h-100" style="background:var(--bg-primary);">
      <div class="asset-summary-label" data-i18n="${labelKey}"></div>
      ${extraHtml}
      <div class="asset-summary-value">${valueHtml}</div>
    </div>
  </div>`;
}

function _cashFlowMonthLabel(monthKey) {
  if (!monthKey) return "-";
  const lang =
    typeof currentLang === "function" ? currentLang() : document.documentElement.lang || "en";
  return new Intl.DateTimeFormat(lang, { month: "long", year: "numeric" }).format(
    new Date(`${monthKey}-01`)
  );
}

function _buildCashFlowOneOffEventsHtml(events) {
  const rows = (events || [])
    .map(
      (
        event
      ) => `<div class="d-flex justify-content-between align-items-center gap-2 py-2" style="border-bottom:1px solid var(--border-color);">
        <div class="min-w-0">
          <div data-i18n="${_eventTranslationKey(event.type)}"></div>
          <div class="small" style="color:var(--text-muted);">${formatDate(event.date) || "-"}</div>
        </div>
        <div class="wf-money fw-bold">${_money(event.amount)}</div>
      </div>`
    )
    .join("");
  return (
    rows ||
    `<div class="small" style="color:var(--text-muted);" data-i18n="cash_flow_no_one_off_events"></div>`
  );
}

function _buildCashFlowSummaryHtml(summary) {
  const largestEvent = summary.largest_cash_event || {};
  const nearestMaturity = summary.nearest_certificate_maturity || {};
  const lowest = summary.lowest_balance || {};
  const monthly = _money(summary.estimated_monthly_spending || 0);
  const assumptions = [
    "cash_flow_assumption_spending",
    "cash_flow_assumption_mortgage",
    "cash_flow_assumption_current_month",
  ]
    .map(
      (key) =>
        `<li class="mb-1"><span data-i18n="${key}"></span>${key.endsWith("spending") ? ` <bdi class="wf-money">${monthly}</bdi>` : ""}</li>`
    )
    .join("");

  return `
    <div class="card border-0" id="cash_flow_summary_section" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
      <div class="card-body" style="padding:20px;">
        <div style="color:var(--text-primary); font-weight:700; margin-bottom:12px;" data-i18n="cash_flow_summary_title"></div>
        <div class="row g-3">
          ${_cashFlowKpiCard("cash_flow_expected_increase", _money(summary.expected_increase || 0))}
          ${_cashFlowKpiCard("cash_flow_expected_decrease", _money(summary.expected_decrease || 0))}
          ${_cashFlowKpiCard("cash_flow_net_change", _money(summary.net_cash_change || 0))}
          ${_cashFlowKpiCard("cash_flow_lowest_balance", _money(lowest.amount || 0), `<div style="color:var(--text-secondary); margin-bottom:6px;">${_cashFlowMonthLabel(lowest.month)}</div>`)}
          ${_cashFlowKpiCard("cash_flow_nearest_maturity", nearestMaturity.amount != null ? _money(nearestMaturity.amount) : `<span data-i18n="no_data"></span>`, `<div style="color:var(--text-secondary); margin-bottom:6px;">${formatDate(nearestMaturity.date) || "-"}</div>`)}
          ${_cashFlowKpiCard("cash_flow_largest_cash_event", largestEvent.amount != null ? _money(Math.abs(largestEvent.amount)) : `<span data-i18n="no_data"></span>`, `<div style="color:var(--text-secondary); margin-bottom:6px;" data-i18n="${_eventTranslationKey(largestEvent.type)}"></div>`)}
        </div>
        <div class="row g-3 mt-1">
          <div class="col-12 col-lg-7">
            <div class="asset-summary-card h-100" style="background:var(--bg-primary);">
              <div class="asset-summary-label mb-2" data-i18n="cash_flow_largest_one_off_events"></div>
              ${_buildCashFlowOneOffEventsHtml(summary.largest_events)}
            </div>
          </div>
          <div class="col-12 col-lg-5">
            <div class="asset-summary-card h-100" style="background:var(--bg-primary);">
              <div class="asset-summary-label mb-2" data-i18n="cash_flow_assumptions_title"></div>
              <div class="mb-2">
                <div class="small" style="color:var(--text-muted);" data-i18n="cash_flow_estimated_monthly_spending"></div>
                <div class="asset-summary-value">${monthly}</div>
              </div>
              <ul class="small ps-3 mb-0" style="color:var(--text-secondary);">${assumptions}</ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}
