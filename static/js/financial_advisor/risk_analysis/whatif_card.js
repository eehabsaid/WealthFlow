"use strict";
// Risk Analysis tab — score block of one "What if I…" card. Direction comes
// from the backend change (negative = safer, shown green); a category that
// already meets its target shows an "Already met" pill instead of numbers.
// ════════════════════════════════════════════════════════════════════════════

function buildRiskWhatIfScoreHtml(item) {
  if (item.already_met) {
    return `<div class="p-2 rounded text-center" style="background:var(--bg-primary);">
      <span class="badge bg-success" data-i18n="risk_analysis_whatif_already_met"></span>
    </div>`;
  }
  const color = item.change > 0 ? "rgb(var(--pal-red-71))" : "rgb(var(--pal-green-49-b))";
  const sign = item.change > 0 ? "+" : "";
  return `<div class="p-2 rounded" style="background:var(--bg-primary);">
      <div class="mb-1" style="color:var(--text-primary); font-size:0.85em;" data-i18n="risk_analysis_score_label"></div>
      <div class="d-flex align-items-end mb-1" dir="ltr">
        <span class="fs-3 fw-bold me-2" style="color:var(--text-primary);">${Math.round(item.current_score)}</span>
        <i class="bi bi-arrow-right me-2 mb-1" style="color:var(--text-primary);"></i>
        <span class="fs-3 fw-bold" style="color:${color};">${Math.round(item.projected_score)}</span>
      </div>
      <div class="d-flex justify-content-between flex-wrap gap-1" style="font-size:0.85em;" dir="ltr">
        <span style="color:var(--text-primary);" data-i18n="risk_analysis_change_label"></span>
        <span style="font-weight:bold; color:${color};">${sign}${item.change} <span data-i18n="risk_analysis_points_unit"></span></span>
      </div>
    </div>`;
}
