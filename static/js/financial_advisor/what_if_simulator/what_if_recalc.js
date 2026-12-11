"use strict";
// What-If Simulator tab — recalculation flow (debounced backend calls,
// comparison/chart refresh, spinner/error banner state). Split out of
// what_if.js (200-line backlog). Bare globals.
// ════════════════════════════════════════════════════════════════════════════

async function _recalculateBackend() {
  const pane = document.getElementById("fa-pane-what-if-simulator");
  if (!pane) return;

  _showRecalculatingState(true);

  const query = new URLSearchParams({
    salary_change_pct: _salaryChangePct,
    expenses_change_pct: _expensesChangePct,
    gold_allocation_target_pct: _goldTargetPct !== null ? _goldTargetPct : "",
    certificate_reinvestment_choice: _reinvestmentChoice,
  });

  try {
    const resp = await fetch(`/api/financial-advisor/what-if-simulator/?${query.toString()}`);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const payload = await resp.json();

    _whatIfData = payload;
    _lastSuccessfulData = payload;
    _hideErrorBanner();
    _updateComparisonAndChart(payload);
  } catch (err) {
    _showErrorBanner();
    if (_lastSuccessfulData) {
      _updateComparisonAndChart(_lastSuccessfulData);
    }
  } finally {
    _showRecalculatingState(false);
  }
}

function _debouncedRecalculate() {
  if (_debounceTimer) clearTimeout(_debounceTimer);
  _debounceTimer = setTimeout(() => {
    _recalculateBackend();
  }, 350);
}

function _updateComparisonAndChart(payload) {
  const compBody = document.getElementById("whatif-comparison-body");
  if (compBody && typeof _buildComparisonRowsHtml === "function") {
    compBody.innerHTML = _buildComparisonRowsHtml(payload);
    if (typeof applyTranslations === "function") applyTranslations();
  }
  const notices = document.getElementById("whatif-notices");
  if (notices) notices.innerHTML = _buildWhatIfNoticesHtml(payload);
  const noDiff = document.getElementById("whatif-no-difference");
  if (noDiff)
    noDiff.innerHTML = payload.no_difference
      ? '<span data-i18n="whatif_no_difference"></span>'
      : "";
  if (typeof applyTranslations === "function") applyTranslations();
  if (typeof _renderWhatIfChart === "function") {
    _renderWhatIfChart(payload);
  }
}

function _buildWhatIfNoticesHtml(payload) {
  const items = (payload && payload.notices) || [];
  if (!items.length) return "";
  const rows = items.map((item) => `<div class="small" data-i18n="${item.key}"></div>`).join("");
  return `<div class="alert alert-info mb-0" role="alert">${rows}</div>`;
}

function _showRecalculatingState(isCalculating) {
  const slot = document.getElementById("whatif-spinner-slot");
  if (!slot) return;
  slot.innerHTML = isCalculating
    ? `<div class="spinner-border spinner-border-sm text-primary" role="status"><span class="visually-hidden" data-i18n="whatif_calculating"></span></div>`
    : "";
  if (isCalculating && typeof applyTranslations === "function") applyTranslations();
}

function _showErrorBanner() {
  const banner = document.getElementById("whatif-error-banner");
  if (banner) banner.classList.remove("d-none");
}

function _hideErrorBanner() {
  const banner = document.getElementById("whatif-error-banner");
  if (banner) banner.classList.add("d-none");
}
