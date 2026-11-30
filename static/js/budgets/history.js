"use strict";

function _budgetHistoryRowHtml(s) {
  const over = s.percent_used >= 100;
  const statusHtml = over
    ? `<span class="rec-status rec-status-overdue" data-i18n="budget_history_status_over">Over limit</span>`
    : `<span class="text-success" data-i18n="budget_history_status_within">Within limit</span>`;
  const estimatedHtml = s.is_estimated
    ? ` <span class="text-secondary" style="font-size:12px" title="${t("budget_history_estimated_note", "Saved after the period ended, so this limit may differ from the one in force at the time.")}" data-i18n="budget_history_estimated">Estimated</span>`
    : "";
  return `
    <tr>
      <td>
        <strong>${wfEsc(s.budget_name)}</strong>
        <div class="text-secondary" style="font-size:12px">${wfEsc(s.category_name || t("budget_all_categories", "All categories"))} · <span data-i18n="period_${wfEsc(s.period)}">${wfEsc(s.period)}</span> · ${wfEsc(s.period_start)}</div>
      </td>
      <td>${s.limit_base.toFixed(2)} ${wfEsc(s.currency_code)}</td>
      <td>${s.spent_base.toFixed(2)}</td>
      <td>${s.percent_used}%</td>
      <td>${statusHtml}${estimatedHtml}</td>
    </tr>`;
}

function _budgetHistoryTableHtml(rows) {
  if (!rows.length) {
    return `<p class="text-secondary" data-i18n="budget_history_empty">No budget history for this month.</p>`;
  }
  return `
    <div class="table-responsive">
      <table class="table table-sm align-middle">
        <thead>
          <tr>
            <th data-i18n="budget_history_col_budget">Budget</th>
            <th data-i18n="budget_history_col_limit">Limit</th>
            <th data-i18n="budget_history_col_spent">Spent</th>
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
    <div class="d-flex justify-content-between align-items-center mt-4 mb-2 flex-wrap gap-2">
      <h5 data-i18n="budget_history_title">Budget History</h5>
      <div class="d-flex align-items-center gap-2">
        <label for="budgetHistoryMonth" class="mb-0" style="font-size:13px" data-i18n="budget_history_month">Month</label>
        <select class="form-select form-select-sm" id="budgetHistoryMonth" style="width:auto" onchange="loadBudgetHistory(this.value)">
          ${months.map((m) => `<option value="${wfEsc(m)}"${m === data.month ? " selected" : ""}>${wfEsc(m)}</option>`).join("")}
        </select>
      </div>
    </div>
    <p class="text-secondary" style="font-size:12px" data-i18n="budget_history_note">Each budget period is saved automatically when you open this page. A past period is frozen when it ends.</p>
    ${_budgetHistoryTableHtml(data.snapshots || [])}`;
  applyTranslations(box);
}
