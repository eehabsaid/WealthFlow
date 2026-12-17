"use strict";
// Risk analysis: derived scores + HTML fragment builder
// This file is part of the financial_advisor module. Do not edit directly.

window.RA = window.RA || {};

window.RA.buildRiskAnalysisFragments = function ({
  health,
  score,
  breakdown,
  findings,
  stressTests,
  sensitivities,
  priorityActions,
  incomeStability,
}) {
  const healthScore = faNumOrNull(health.score);
  const healthRing = `conic-gradient(rgb(var(--pal-green-49-b)) ${Math.max(0, Math.min(100, healthScore))}%, rgb(var(--pal-slate-64), 0.2) 0)`;

  const riskScore = faNumOrNull(score.score);
  const riskColor =
    riskScore > 66
      ? "rgb(var(--pal-red-59))"
      : riskScore > 33
        ? "rgb(var(--pal-amber-50))"
        : "rgb(var(--pal-green-49-b))";
  const riskRing = `conic-gradient(${riskColor} ${Math.max(0, Math.min(100, riskScore))}%, rgb(var(--pal-slate-64), 0.2) 0)`;

  const breakdownHtml = breakdown
    .map((item) => {
      const levelColorClass =
        item.level === "high"
          ? "portfolio-badge-high"
          : item.level === "moderate"
            ? "portfolio-badge-medium"
            : "portfolio-badge-low";
      const barColor =
        item.level === "high"
          ? "rgb(var(--pal-red-59))"
          : item.level === "moderate"
            ? "rgb(var(--pal-amber-50))"
            : "rgb(var(--pal-green-49-b))";
      const paramsStr = JSON.stringify(item.reason_params || {})
        .replace(/'/g, "&apos;")
        .replace(/"/g, "&quot;");
      return `
      <div class="mb-3">
        <div class="d-flex align-items-center mb-1">
          <div style="flex:1; color: var(--text-primary);">
            <i class="bi bi-circle-fill me-3" style="color:${barColor};font-size:1.2rem; min-width: 24px; text-align: center;"></i>
            <strong data-i18n="${item.label_key}"></strong>
          </div>
          
          <div style="flex:1; padding:0 10px;">
            <!-- FIX: Added border and background fallback so empty track stays perfectly visible -->
            <div class="progress" style="height: 10px; background: rgb(var(--pal-slate-65), 0.15); border: 1px solid rgb(var(--pal-slate-65), 0.1);">
              <div class="progress-bar" role="progressbar" style="width: ${item.score}%; background:${barColor};" aria-valuenow="${item.score}" aria-valuemin="0" aria-valuemax="100"></div>
            </div>
          </div>
          
          <div style="width:70px; text-align:right; font-weight:bold; color: var(--text-primary); font-size: 0.95em;">
            <span style="font-size: 0.9em; font-weight: bold;">${Math.round(item.score)}</span>
            <span style="font-size: 0.9em; font-weight: bold;">/100</span>
          </div>
          
          <div style="width:100px; text-align:right;">
            <span class="portfolio-severity-badge ${levelColorClass}" data-i18n="${item.level_key}"></span>
          </div>
        </div>
        
        <div style="padding-inline-start: 20px; font-size: 0.85em; color: var(--text-primary);" 
            data-i18n-key="${item.reason_key}" 
            data-i18n-params="${paramsStr}">
        </div>
      </div>
    `;
    })
    .join("");

  const findingsHtml = findings
    .map((item) => {
      const paramsStr = JSON.stringify(item.title_params || {})
        .replace(/'/g, "&apos;")
        .replace(/"/g, "&quot;");
      return `
    <div class="d-flex mb-3 align-items-start">
      <div class="me-3 mt-1">
        <i class="bi ${item.severity === "high" ? "bi-exclamation-triangle-fill" : item.severity === "medium" ? "bi-exclamation-circle-fill" : item.severity === "low" ? "bi-check-circle-fill" : "bi-info-circle-fill"}" style="font-size:1.5rem;color:${item.severity === "high" ? "rgb(var(--pal-red-59))" : item.severity === "medium" ? "rgb(var(--pal-amber-50))" : item.severity === "low" ? "rgb(var(--pal-green-49-b))" : "rgb(var(--pal-blue-50))"};"></i>
      </div>
      <div>
        <div style="font-weight:bold; color:var(--text-primary); font-size: 1.15em;" data-i18n-key="${item.title_key}" data-i18n-params="${paramsStr}"></div>
        <div style="color:var(--text-secondary); font-size:0.9em;" data-i18n="${item.desc_key}"></div>
      </div>
    </div>
    `;
    })
    .join("");

  const stressHtml = stressTests
    .map(
      (item) => `
    <div class="d-flex align-items-center mb-3 p-3 rounded" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
      <div class="me-3" style="min-width: 90px; text-align: end;" dir="ltr">
        <span class="fs-5" style="font-weight:bold; color:${item.impact_pct >= 0 ? "rgb(var(--pal-green-49-b))" : "rgb(var(--pal-red-71))"};">${item.impact_pct >= 0 ? "+" : ""}${fmtPct(item.impact_pct)}</span>
        <div style="font-size:0.75em; color:${item.impact_amount >= 0 ? "rgb(var(--pal-green-49-b))" : "rgb(var(--pal-red-71))"};">${item.impact_amount >= 0 ? "+" : ""}${fmt(item.impact_amount)}</div>
      </div>
      <div style="flex:3; padding:0 15px; border-inline-start: 1px solid var(--border-color);">
        <div style="font-weight:bold; color:var(--text-primary); font-size: 1.15em; margin-bottom: 4px;" data-i18n="${item.title_key}"></div>
        <div style="color:var(--text-primary); font-size: 0.85em;" data-i18n="${item.desc_key}"></div>
      </div>
      <div class="ms-3">
        <div style="width:40px;height:40px;border-radius:50%;background:var(--bg-primary);display:flex;align-items:center;justify-content:center; border: 1px solid var(--border-color);">
          <i class="bi ${wfEsc(item.icon)}" style="color:var(--text-primary); font-size:1.2rem;"></i>
        </div>
      </div>
    </div>
  `
    )
    .join("");

  const sensitivitiesHtml = sensitivities
    .map(
      (item) => `
    <div class="col-12 col-md-6 col-xl-3 mb-3">
      <div class="p-3 rounded h-100 d-flex flex-column" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
        <div class="d-flex align-items-center mb-2">
          <i class="bi ${wfEsc(item.icon)} me-2 fs-5" style="color:var(--text-primary);"></i>
          <span style="font-weight:bold; color:var(--text-primary);" data-i18n="${item.action_key}"></span>
        </div>
        <div class="mb-3" style="font-size:0.85em; color:var(--text-primary); flex-grow:1;" data-i18n="${item.title_key}"></div>
        ${buildRiskWhatIfScoreHtml(item)}
      </div>
    </div>
  `
    )
    .join("");

  const actionsHtml = priorityActions
    .map(
      (item) => `
    <div class="d-flex mb-3 p-3 rounded align-items-start" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
      <div class="me-3 mt-1">
        <div style="width:32px;height:32px;border-radius:50%;background:${item.priority_num === 1 ? "rgb(var(--pal-red-59))" : item.priority_num === 2 ? "rgb(var(--pal-amber-50))" : "rgb(var(--pal-blue-50))"};color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold;font-size:0.9rem;">${item.priority_num}</div>
      </div>
      <div style="flex:1;">
        <h6 style="color:var(--text-primary); font-weight:bold; margin-bottom: 5px;" data-i18n="${item.title_key}"></h6>
        <p style="color:var(--text-secondary); font-size: 0.9em; margin-bottom: 12px;" data-i18n="${item.desc_key}"></p>
        <div class="d-flex flex-wrap gap-2 align-items-center">
          <span class="portfolio-severity-badge ${item.impact === "High" ? "portfolio-badge-low" : item.impact === "Medium" ? "portfolio-badge-medium" : "portfolio-badge-high"}">
            <i class="bi bi-lightning-charge me-1"></i> <span data-i18n="risk_analysis_actions_col_impact"></span>: <span data-i18n="${item.impact_key}"></span>
          </span>
          <span class="portfolio-severity-badge ${item.difficulty === "Easy" ? "portfolio-badge-low" : item.difficulty === "Medium" ? "portfolio-badge-medium" : "portfolio-badge-high"}">
            <i class="bi bi-tools me-1"></i> <span data-i18n="risk_analysis_actions_col_diff"></span>: <span data-i18n="${item.difficulty_key}"></span>
          </span>
          <div class="ms-auto" style="font-weight:bold; color:rgb(var(--pal-green-49-b)); font-size:0.9em;">
            <i class="bi bi-graph-down-arrow me-1"></i> -${item.improvement} pts
          </div>
        </div>
      </div>
    </div>
  `
    )
    .join("");

  const incomeSources = incomeStability.sources || [];
  const incomeHtml = incomeSources
    .map(
      (s) => `
    <div class="d-flex justify-content-between mb-2">
      <div style="color:var(--text-primary);"><i class="bi bi-circle-fill me-2" style="font-size:0.5em;color:${s.id === "salary" ? "rgb(var(--pal-green-49-b))" : "rgb(var(--pal-blue-50))"};"></i><span data-i18n="${s.label_key}"></span></div>
      <div style="font-weight:bold; color:var(--text-primary);">${fmtPct(s.percentage)}</div>
    </div>
  `
    )
    .join("");

  return {
    healthScore,
    healthRing,
    riskScore,
    riskRing,
    riskColor,
    breakdownHtml,
    findingsHtml,
    stressHtml,
    sensitivitiesHtml,
    actionsHtml,
    incomeHtml,
  };
};
