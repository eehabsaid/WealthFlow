"use strict";
// Wealth growth tab — "Assumptions" panel and forecast warnings. Every value
// is read from the payload (backend advisor_config); nothing is hardcoded here.
// ════════════════════════════════════════════════════════════════════════════

const _WEALTH_SCENARIO_ORDER = ["conservative", "expected", "optimistic"];

function _buildWealthGrowthWarningsHtml(payload) {
  const warnings = (payload?.series?.expected?.warnings || []).map((item) => {
    const amount = item.shortfall ? `: ${_money(item.shortfall)}` : "";
    return `<div class="small"><span data-i18n="${item.key}"></span>${amount}</div>`;
  });
  if (!warnings.length) return "";
  return `<div class="alert alert-warning mb-3" role="alert">${warnings.join("")}</div>`;
}

function _buildWealthGrowthAssumptionsHtml(payload) {
  const assumptions = payload?.assumptions || {};
  const rows = [
    ["wealth_growth_assumption_gold", (a) => `${fmtpresent(a.gold_monthly_pct)}%`],
    ["wealth_growth_assumption_fixed_assets", (a) => `${fmtpresent(a.fixed_asset_annual_pct)}%`],
    [
      "wealth_growth_assumption_expense_growth",
      (a) => `${fmtpresent(a.expense_growth_annual_pct)}%`,
    ],
    [
      "wealth_growth_assumption_cert_rate",
      (a) => `${fmtpresent(a.certificate_rate_factor * 100)}%`,
    ],
  ];
  const header = _WEALTH_SCENARIO_ORDER
    .map((name) => `<th class="text-end" data-i18n="wealth_growth_scenario_${name}"></th>`)
    .join("");
  const body = rows
    .map(
      ([key, format]) => `<tr>
        <td data-i18n="${key}"></td>
        ${_WEALTH_SCENARIO_ORDER.map((name) => `<td class="text-end" dir="ltr">${assumptions[name] ? format(assumptions[name]) : "-"}</td>`).join("")}
      </tr>`
    )
    .join("");
  const mode = assumptions.expected?.certificate_mode || "reinvest";
  return `<div class="card border-0 mb-4" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
    <div class="card-body" style="padding:20px;">
      <div style="color:var(--text-primary); font-weight:700; margin-bottom:12px;" data-i18n="wealth_growth_assumptions_title"></div>
      <div style="overflow-x:auto;">
        <table class="table table-sm mb-2" style="color:var(--text-primary); min-width:320px;">
          <thead><tr><th></th>${header}</tr></thead>
          <tbody>${body}</tbody>
        </table>
      </div>
      <div class="small" style="color:var(--text-secondary);" data-i18n="wealth_growth_cert_mode_${mode}"></div>
      <div class="small" style="color:var(--text-secondary);" data-i18n="wealth_growth_assumptions_note"></div>
    </div>
  </div>`;
}
