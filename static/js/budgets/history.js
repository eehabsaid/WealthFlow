"use strict";

function _budgetHistoryRowHtml(s) {
  const percent = Math.max(Number(s.percent_used) || 0, 0);
  const progress = Math.min(percent, 100);
  const over = percent >= 100;
  const threshold = Number(s.alert_threshold_percent) || 80;
  const near = !over && percent >= threshold;
  let statusHtml = `<span class="bud-pill bud-pill--ok"><i class="bi bi-check-circle"></i><span data-i18n="budget_history_status_within">Within limit</span></span>`;
  if (over) {
    statusHtml = `<span class="bud-pill bud-pill--over"><i class="bi bi-x-octagon"></i><span data-i18n="budget_history_status_over">Over limit</span></span>`;
  } else if (near) {
    statusHtml = `<span class="bud-pill bud-pill--warn"><i class="bi bi-exclamation-triangle"></i><span data-i18n="budget_history_status_near">Near limit</span></span>`;
  }
  const estimatedHtml = s.is_estimated
    ? ` <span class="bud-pill bud-pill--muted" title="${wfEsc(t("budget_history_estimated_note", "Saved after the period ended, so this limit may differ from the one in force at the time."))}" data-i18n="budget_history_estimated">Estimated</span>`
    : "";
  return `
    <tr>
      <td>
        <strong>${wfEsc(s.budget_name)}</strong>
        <div class="bud-meta">${wfEsc(s.category_name || t("budget_all_categories", "All categories"))} · <span data-i18n="period_${wfEsc(s.period)}">${wfEsc(s.period)}</span> · ${wfEsc(s.period_start)}</div>
      </td>
      <td class="num">${Number(s.limit_base).toFixed(2)} ${wfEsc(s.currency_code)}</td>
      <td class="num">${Number(s.spent_base).toFixed(2)}</td>
      <td><span class="mini-bar"><span class="${over ? "over" : near ? "warn" : ""}" data-progress-pct="${progress}"></span></span>${wfEsc(s.percent_used)}%</td>
      <td>${statusHtml}${estimatedHtml}</td>
    </tr>`;
}

function _budgetHistoryTableHtml(rows) {
  if (!rows.length) {
    return `<p class="bud-history-empty" data-i18n="budget_history_empty">No budget history for this month.</p>`;
  }
  return `
    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th data-i18n="budget_history_col_budget">Budget</th>
            <th class="num" data-i18n="budget_history_col_limit">Limit</th>
            <th class="num" data-i18n="budget_history_col_spent">Spent</th>
            <th data-i18n="budget_history_col_used">Used</th>
            <th data-i18n="budget_history_col_status">Status</th>
          </tr>
        </thead>
        <tbody>${rows.map(_budgetHistoryRowHtml).join("")}</tbody>
      </table>
    </div>`;
}

async function loadBudgetHistory(month) {
  const box = document.getElementById("budgetHistory");
  if (!box) return;
  const query = month ? `?month=${encodeURIComponent(month)}` : "";
  const res = await fetch(`/api/budgets/history/${query}`);
  if (!res.ok) {
    box.innerHTML = `<p class="text-danger" data-i18n="budget_history_load_error">Could not load budget history.</p>`;
    applyTranslations(box);
    return;
  }
  const data = await res.json();
  const months = [...new Set([data.month, ...(data.available_months || [])])].sort().reverse();
  box.innerHTML = `
    <div class="bud-section">
      <h2 class="bud-section__title"><i class="bi bi-clock-history"></i><span data-i18n="budget_history_title">Budget History</span></h2>
    </div>
    <section class="surface-panel surface-panel--flush">
      <div class="bud-toolbar">
        <p data-i18n="budget_history_note">Each budget period is saved automatically when you open this page. A past period is frozen when it ends.</p>
        <label class="bud-meta" for="budgetHistoryMonth"><span data-i18n="budget_history_month">Month</span>
          <select class="bud-select" id="budgetHistoryMonth" onchange="loadBudgetHistory(this.value)">
          ${months.map((m) => `<option value="${wfEsc(m)}"${m === data.month ? " selected" : ""}>${wfEsc(m)}</option>`).join("")}
          </select>
        </label>
      </div>
      ${_budgetHistoryTableHtml(data.snapshots || [])}
    </section>`;
  applyTranslations(box);
  _budgetApplyProgressWidths(box);
}
