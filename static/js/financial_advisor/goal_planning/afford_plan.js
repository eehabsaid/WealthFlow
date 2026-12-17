"use strict";
// Goal Planning tab — "Can I afford my plan?" card and the suggested funding order.
// Every number comes from the backend goal summary (capacity = income − expenses − mortgage,
// waterfall funding by priority then due date); nothing is recomputed here.
// ════════════════════════════════════════════════════════════════════════════

function _goalFundingStateKey(state) {
  return `goal_planning_funding_${state || "none"}`;
}

function _renderGoalFundingOrderRows(goals) {
  const ordered = (goals || [])
    .filter((goal) => Number(goal.funding_order) > 0)
    .sort((a, b) => a.funding_order - b.funding_order);
  const unfunded = (goals || []).filter(
    (goal) => !(Number(goal.funding_order) > 0) && goal.status !== "achieved"
  );
  return [...ordered, ...unfunded]
    .map(
      (
        goal,
        index
      ) => `<div class="d-flex justify-content-between align-items-center gap-2 py-2" style="border-bottom:1px solid var(--border-color);">
        <div class="min-w-0">
          <div class="fw-semibold">${goal.funding_order > 0 ? `${index + 1}. ` : ""}${faNameHtml(goal.name)}</div>
          <div class="small" style="color:var(--text-muted);" data-i18n="${_goalFundingStateKey(goal.funding_state)}"></div>
        </div>
        <div class="text-end">
          <div class="wf-money fw-bold">${faMoney(goal.funded_monthly_base)}</div>
          <div class="small wf-money" style="color:var(--text-muted);">/ ${faMoney(goal.monthly_required_base)}</div>
        </div>
      </div>`
    )
    .join("");
}

function _renderGoalAffordPlanSection(summary, goals) {
  const capacity = Number(summary.monthly_capacity_base || 0);
  const required = Number(summary.required_monthly_base || 0);
  const coverage = Math.max(0, Math.min(100, Number(summary.coverage_pct || 0)));
  const gap = Math.max(0, required - capacity);
  const income = Number(summary.monthly_income_base || 0);
  const expenses = Number(summary.monthly_expenses_base || 0);
  const mortgage = Number(summary.monthly_mortgage_base || 0);
  const barColor =
    coverage >= 100
      ? "var(--accent-green)"
      : coverage >= 50
        ? "rgb(var(--pal-amber-50-b))"
        : "var(--accent-red)";
  return `
    <div class="card border-0 mb-3" id="goal_afford_plan" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
      <div class="card-body" style="padding:20px;">
        <div class="fw-bold mb-3" style="color:var(--text-primary);" data-i18n="goal_planning_afford_title"></div>
        <div class="row g-3">
          <div class="col-12 col-md-6">
            <div class="asset-summary-card h-100" style="background:var(--bg-primary);">
              <div class="asset-summary-label" data-i18n="goal_planning_afford_capacity"></div>
              <div class="asset-summary-value">${_money(capacity)}</div>
              <div class="small mt-1" style="color:var(--text-muted);">
                <span data-i18n="goal_planning_afford_income"></span> <bdi class="wf-money">${_money(income)}</bdi> −
                <span data-i18n="goal_planning_afford_expenses"></span> <bdi class="wf-money">${_money(expenses)}</bdi>${mortgage > 0 ? ` − <span data-i18n="goal_planning_afford_mortgage"></span> <bdi class="wf-money">${_money(mortgage)}</bdi>` : ""}
              </div>
            </div>
          </div>
          <div class="col-12 col-md-6">
            <div class="asset-summary-card h-100" style="background:var(--bg-primary);">
              <div class="asset-summary-label" data-i18n="goal_planning_afford_required"></div>
              <div class="asset-summary-value">${_money(required)}</div>
              <div class="small mt-1" style="color:var(--text-muted);"><span data-i18n="goal_planning_afford_gap"></span> <bdi class="wf-money">${_money(gap)}</bdi></div>
            </div>
          </div>
        </div>
        <div class="mt-3">
          <div class="d-flex justify-content-between small mb-1" style="color:var(--text-secondary);">
            <span data-i18n="goal_planning_afford_coverage"></span><span dir="ltr">${faPct(Math.round(coverage))}</span>
          </div>
          <div style="background:rgb(var(--pal-slate-64), 0.15); height:8px; border-radius:4px; overflow:hidden;">
            <div style="width:${coverage}%; height:100%; background:${barColor};"></div>
          </div>
        </div>
        <div class="fw-bold mt-4 mb-1" style="color:var(--text-primary);" data-i18n="goal_planning_funding_order_title"></div>
        <div>${_renderGoalFundingOrderRows(goals)}</div>
      </div>
    </div>`;
}
