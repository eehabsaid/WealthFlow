"use strict";
// Overview tab — Risk Profile card body. The score, level and category come
// from the Risk Analysis payload; with no data an explicit empty state shows.
// ════════════════════════════════════════════════════════════════════════════

function buildOverviewRiskBodyHtml(risk) {
  if (!risk || !risk.has_data) {
    return `<div class="overview-summary-body" style="min-height: auto; flex:1 1 auto; display:flex; flex-direction:column; justify-content:center;">
      <div class="overview-empty-state" data-i18n="overview_risk_no_data"></div>
    </div>`;
  }
  const score = Math.max(0, Math.min(100, Number(risk.score || 0)));
  return `<div class="overview-summary-body" style="min-height: auto; flex:1 1 auto; display:flex; flex-direction:column; justify-content:center;">
      <div class="overview-summary-stats mb-2">
        <div class="overview-stat-row">
          <div class="overview-stat-label" style="color: var(--text-secondary);" data-i18n="overview_risk_level"></div>
          <div class="overview-stat-value text-info fw-bold" data-i18n="${risk.level_key}"></div>
        </div>
        <div class="overview-stat-row">
          <div class="overview-stat-label" style="color: var(--text-secondary);" data-i18n="overview_risk_highest"></div>
          <div class="overview-stat-value text-warning fw-bold" data-i18n="${risk.highest_risk_category_key}"></div>
        </div>
        <div class="overview-stat-row">
          <div class="overview-stat-label" style="color: var(--text-secondary);" data-i18n="overview_risk_score"></div>
          <div class="overview-stat-value fw-bold" style="color: var(--text-primary);">${score}/100</div>
        </div>
      </div>
      <div style="background:rgb(var(--pal-slate-64), 0.12); height:6px; border-radius:3px; overflow:hidden; margin: 8px 0 12px 0;">
        <div style="width:${score}%; height:100%; background:var(--accent-primary); border-radius:3px;"></div>
      </div>
    </div>`;
}
