"use strict";
// Financial Advisor — shared "Data basis" strip: the expense baseline and liquid assets
// every tab reads. One backend source (/api/financial-advisor/data-basis/); all text is i18n.
// ════════════════════════════════════════════════════════════════════════════

function _faDataBasisHtml(data) {
  const expenses = data.monthly_expenses || {};
  const noteKey =
    expenses.basis === "full_months"
      ? "advisor_data_basis_expenses_note"
      : expenses.basis === "prorated_current"
        ? "advisor_data_basis_expenses_prorated"
        : "advisor_data_basis_expenses_none";
  const note = window.SP
    ? window.SP.fmt(noteKey, { months: expenses.months_used || 0 })
    : t(noteKey).replace("{months}", expenses.months_used || 0);
  const money = (value) =>
    `<bdi class="wf-money">${fmt(Number(value || 0))} ${baseCurrencyCode()}</bdi>`;
  return `
    <div class="fa-data-basis-item">
      <div class="fa-data-basis-label" data-i18n="advisor_data_basis_expenses"></div>
      <div class="fa-data-basis-value">${money(expenses.amount)}</div>
      <div class="fa-data-basis-note">${_escapeHtml(note)}</div>
    </div>
    <div class="fa-data-basis-item">
      <div class="fa-data-basis-label" data-i18n="advisor_data_basis_liquid"></div>
      <div class="fa-data-basis-value">${money(data.liquid_assets?.amount)}</div>
      <div class="fa-data-basis-note" data-i18n="advisor_data_basis_liquid_note"></div>
    </div>
    <div class="fa-data-basis-shared" data-i18n="advisor_data_basis_shared"></div>`;
}

async function loadFinancialAdvisorDataBasis() {
  const strip = document.getElementById("faDataBasis");
  if (!strip) return;
  try {
    const resp = await fetch("/api/financial-advisor/data-basis/");
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    strip.innerHTML = _faDataBasisHtml(await resp.json());
    if (typeof applyTranslations === "function") applyTranslations();
  } catch (err) {
    strip.innerHTML = "";
  }
}
