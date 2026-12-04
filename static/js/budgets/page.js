"use strict";

function _budgetAlertHtml(alert) {
  const iconByType = {
    budget_exceeded: "bi-exclamation-octagon",
    budget_threshold: "bi-exclamation-triangle",
    recurring_due_soon: "bi-clock",
    recurring_overdue: "bi-alarm",
  };
  let text = "";
  if (alert.type === "budget_exceeded") {
    text = `${wfEsc(alert.budget_name)}: ${wfEsc(alert.percent_used)}% ${t("budget_alert_exceeded_suffix", "of budget used")}`;
  } else if (alert.type === "budget_threshold") {
    text = `${wfEsc(alert.budget_name)}: ${wfEsc(alert.percent_used)}% ${t("budget_alert_threshold_suffix", "of budget used")}`;
  } else if (alert.type === "recurring_due_soon") {
    text = `${wfEsc(alert.recurring_name)} ${t("recurring_due_on", "due on")} ${wfEsc(alert.next_run_date)}`;
  } else {
    text = `${wfEsc(alert.recurring_name)} ${t("recurring_overdue_since", "overdue since")} ${wfEsc(alert.next_run_date)}`;
  }
  const tone =
    alert.type === "budget_exceeded" || alert.type === "recurring_overdue"
      ? "tone-negative"
      : "tone-warning";
  return `<div class="bud-alert"><i class="bi ${iconByType[alert.type] || "bi-info-circle"} ${tone}"></i><span>${text}</span></div>`;
}

function _budgetKpiCardsHtml(k) {
  const card = (labelKey, value, icon, tone, subKey, subText) => `
    <div class="bud-kpi">
      <div class="bud-kpi__head"><i class="bi ${icon} tone-${tone}"></i><span data-i18n="${labelKey}">${t(labelKey, labelKey)}</span></div>
      <div class="bud-kpi__value${tone === "negative" && value > 0 ? " tone-negative" : ""}">${value}</div>
      ${subKey ? `<div class="bud-kpi__sub" data-i18n="${subKey}">${subText}</div>` : ""}
    </div>`;
  return `
    <section class="bud-kpis">
      ${card("budgets_kpi_active", k.active, "bi-wallet2", "primary")}
      ${card("budgets_kpi_over", k.over, "bi-exclamation-octagon", "negative")}
      ${card("budgets_kpi_due_soon", k.due_soon, "bi-clock-history", "warning", "budgets_kpi_due_soon_sub", t("budgets_kpi_due_soon_sub", "next 7 days"))}
      ${card("budgets_kpi_overdue", k.overdue, "bi-calendar-x", "muted")}
    </section>`;
}

function _budgetRowHtml(b) {
  const usedPercent = Math.max(Number(b.percent_used) || 0, 0);
  const percent = Math.min(usedPercent, 100);
  const state =
    usedPercent >= 100 ? "over" : usedPercent >= Number(b.alert_threshold_percent) ? "warn" : "ok";
  const limit = Number(b.amount_base) || 0;
  const spent = Number(b.spent_base) || 0;
  const remaining = Math.max(limit - spent, 0);
  const overspent = Math.max(spent - limit, 0);
  const categoryIcon = b.category_icon ? wfEsc(b.category_icon) : '<i class="bi bi-wallet2"></i>';
  const statusKey = {
    ok: "budget_status_on_track",
    warn: "budget_status_near_limit",
    over: "budget_status_over",
  }[state];
  const statusText = { ok: "On track", warn: "Near limit", over: "Over" }[state];
  return `
    <article class="bud-card${state === "over" ? " bud-card--over" : ""}">
      <div class="bud-card__head">
        <div class="bud-chip">${categoryIcon}</div>
        <div class="bud-card__body">
          <h3 class="bud-card__name">${wfEsc(b.name)}</h3>
          <div class="bud-meta">${wfEsc(b.category_name || t("budget_all_categories", "All categories"))} · <span data-i18n="period_${wfEsc(b.period)}">${wfEsc(b.period)}</span></div>
        </div>
        <div class="bud-card__actions">
          <button type="button" class="btn-icon" title="${wfEsc(t("edit", "Edit"))}" aria-label="${wfEsc(t("edit", "Edit"))}" onclick="showBudgetModal(${JSON.stringify(b).replace(/"/g, "&quot;")})"><i class="bi bi-pencil"></i></button>
          <button type="button" class="btn-icon del" title="${wfEsc(t("delete", "Delete"))}" aria-label="${wfEsc(t("delete", "Delete"))}" onclick="deleteBudget(${b.id})"><i class="bi bi-trash"></i></button>
        </div>
      </div>
      <div class="bud-progress" role="progressbar" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100">
        <div class="bud-progress__bar${state === "ok" ? "" : ` bud-progress__bar--${state === "warn" ? "warn" : "over"}`}" data-progress-pct="${percent}"></div>
      </div>
      <div class="bud-amounts">
        <span><strong>${fmtNum(spent, 2)}</strong> / ${fmtNum(limit, 2)} ${wfEsc(b.currency_code)}</span>
        <span class="bud-pill bud-pill--${state}"><i class="bi ${state === "ok" ? "bi-check-circle" : state === "warn" ? "bi-exclamation-triangle" : "bi-x-octagon"}"></i><span data-i18n="${statusKey}">${t(statusKey, statusText)}</span> · ${localizeDigits(b.percent_used)}${isArabicUI() ? "٪" : "%"}</span>
      </div>
      <div class="bud-amounts"><span class="remain${state === "over" ? " tone-negative" : ""}">${fmtNum(state === "over" ? overspent : remaining, 2)} ${wfEsc(b.currency_code)} <span data-i18n="${state === "over" ? "budget_over_by" : "budget_left"}">${t(state === "over" ? "budget_over_by" : "budget_left", state === "over" ? "over" : "left")}</span></span></div>
    </article>`;
}

function _recurringRowHtml(r) {
  let status = "";
  const isOverdue = r.due_status === "overdue";
  if (r.due_status === "inactive") {
    status = `<span class="bud-pill bud-pill--muted" data-i18n="recurring_inactive">Inactive</span>`;
  } else if (isOverdue) {
    status = `<span class="bud-pill bud-pill--over" data-i18n="overdue">Overdue</span>`;
  } else if (r.due_status === "due_soon") {
    status = `<span class="bud-pill bud-pill--warn" data-i18n="recurring_status_due_soon">Due soon</span>`;
  }
  return `
    <article class="bud-rec${isOverdue ? " bud-rec--overdue" : ""}">
      <div class="bud-chip"><i class="bi bi-arrow-repeat"></i></div>
      <div class="bud-rec__main">
        <div class="bud-rec__name">${wfEsc(r.name)}</div>
        <div class="bud-rec__meta">
          <span data-i18n="frequency_${wfEsc(r.frequency)}">${wfEsc(r.frequency)}</span><span class="dot">·</span>
          <span><span data-i18n="recurring_next_run">Next</span>: ${wfEsc(r.next_run_date)}</span>${status ? status : ""}
        </div>
      </div>
      <div class="bud-rec__amount">${wfEsc(r.amount)} ${wfEsc(r.currency_code)}</div>
      <div class="bud-card__actions">
        <button type="button" class="btn-icon" title="${wfEsc(t(r.is_active ? "recurring_pause" : "recurring_resume", r.is_active ? "Pause" : "Resume"))}" aria-label="${wfEsc(t(r.is_active ? "recurring_pause" : "recurring_resume", r.is_active ? "Pause" : "Resume"))}" onclick="toggleRecurringActive(${r.id}, ${!r.is_active})"><i class="bi ${r.is_active ? "bi-pause-circle" : "bi-play-circle"}"></i></button>
        <button type="button" class="btn-icon" title="${wfEsc(t("edit", "Edit"))}" aria-label="${wfEsc(t("edit", "Edit"))}" onclick="showRecurringModal(${JSON.stringify(r).replace(/"/g, "&quot;")})"><i class="bi bi-pencil"></i></button>
        <button type="button" class="btn-icon del" title="${wfEsc(t("delete", "Delete"))}" aria-label="${wfEsc(t("delete", "Delete"))}" onclick="deleteRecurring(${r.id})"><i class="bi bi-trash"></i></button>
      </div>
    </article>`;
}

function _budgetApplyProgressWidths(root) {
  root.querySelectorAll("[data-progress-pct]").forEach((el) => {
    const percent = Number(el.dataset.progressPct);
    el.style.setProperty(
      "--pct",
      String(Number.isFinite(percent) ? Math.min(Math.max(percent, 0), 100) : 0)
    );
  });
}

async function renderBudgets() {
  const mc = document.getElementById("main-content");
  mc.innerHTML =
    '<div class="spinner-overlay"><div class="spinner-border text-primary"></div></div>';

  const [budgetsRes, recurringRes, alertsRes, catRes, curRes, bankRes, settingsRes] =
    await Promise.all([
      fetch("/api/budgets/"),
      fetch("/api/recurring-transactions/"),
      fetch("/api/budgets/alerts/"),
      fetch("/api/expense-categories/"),
      fetch("/api/currencies/"),
      fetch("/api/banks/"),
      fetch("/api/settings/"),
    ]);
  const autoPost =
    ((await settingsRes.json().catch(() => ({}))).settings || {}).recurring_auto_post_on_login ===
    "true";
  const budgets = (await budgetsRes.json()).budgets || [];
  const recurring = (await recurringRes.json()).recurring_transactions || [];
  const alertsPayload = await alertsRes.json();
  const alerts = alertsPayload.alerts || [];
  const kpis = alertsPayload.kpis || { active: 0, over: 0, due_soon: 0, overdue: 0 };
  window._expCategories = (await catRes.json()).categories || [];
  window._expCurrencies = (await curRes.json()).currencies || [];
  window._expBanks = ((await bankRes.json()).banks || []).filter((b) => b.is_active !== false);

  mc.innerHTML = `
    <div class="page-header">
      <div><div class="page-title"><i class="bi bi-piggy-bank"></i><span data-i18n="nav_budgets">${t("nav_budgets", "Budgets")}</span></div></div>
    </div>
    <div class="budgets-content">
      ${_budgetKpiCardsHtml(kpis)}
      ${
        alerts.length
          ? `<section class="bud-alerts">
              <h2 class="bud-alerts__title"><i class="bi bi-bell"></i><span data-i18n="budget_alerts">${t("budget_alerts", "Alerts")}</span></h2>
              ${alerts.map(_budgetAlertHtml).join("")}
            </section>`
          : ""
      }
      <div class="bud-section">
        <h2 class="bud-section__title"><i class="bi bi-bullseye"></i><span data-i18n="budgets_section_budgets">${t("budgets_section_budgets", "Budgets")}</span><span class="bud-count">${budgets.length}</span></h2>
      </div>
      ${budgets.length ? `<div class="bud-grid">${budgets.map(_budgetRowHtml).join("")}</div>` : `<p class="bud-empty" data-i18n="no_budgets_yet">${t("no_budgets_yet", "No budgets yet.")}</p>`}
      <div id="budgetHistory"></div>

      <div class="bud-section">
        <h2 class="bud-section__title"><i class="bi bi-arrow-repeat"></i><span data-i18n="recurring_section_title">${t("recurring_section_title", "Recurring transactions")}</span><span class="bud-count">${recurring.length}</span></h2>
        <div class="bud-actions">
          <button type="button" class="btn-secondary-custom" onclick="processDueRecurring()"><i class="bi bi-lightning-charge"></i><span data-i18n="btn_process_due">${t("btn_process_due", "Post Due Now")}</span></button>
          <button type="button" class="btn-primary-custom" onclick="showRecurringModal(null)"><i class="bi bi-plus-lg"></i><span data-i18n="btn_add_recurring">${t("btn_add_recurring", "Add Recurring")}</span></button>
        </div>
      </div>
      <label class="bud-auto" for="recurringAutoPost">
        <span class="switch"><input type="checkbox" id="recurringAutoPost" ${autoPost ? "checked" : ""} onchange="saveRecurringAutoPost(this.checked)"><span></span></span>
        <span data-i18n="recurring_auto_post_label">${t("recurring_auto_post_label", "Post due recurring transactions automatically when I sign in")}</span>
      </label>
      ${recurring.length ? recurring.map(_recurringRowHtml).join("") : `<p class="bud-empty" data-i18n="no_recurring_yet">${t("no_recurring_yet", "No recurring transactions yet.")}</p>`}
    </div>`;
  applyTranslations();
  _budgetApplyProgressWidths(mc);
  loadBudgetHistory();
}
