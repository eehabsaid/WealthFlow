"use strict";
// Portfolio optimizer tab rendering and load handlers
// This file is part of the financial_advisor module. Do not edit directly.

function _renderPortfolioOptimizerLoading() {
  const pane = document.getElementById("fa-pane-portfolio-optimizer");
  if (!pane) return;
  pane.innerHTML = `
    <div class="card border-0" style="background:var(--bg-secondary); border:1px solid var(--border-color);">
      <div class="card-body" style="padding:24px; color:var(--text-secondary);" data-i18n="portfolio_optimizer_loading"></div>
    </div>
  `;
  applyTranslations();
}

function _renderPortfolioOptimizerError() {
  const pane = document.getElementById("fa-pane-portfolio-optimizer");
  if (!pane) return;
  pane.innerHTML = `
    <div class="alert alert-danger" style="background:var(--bg-secondary); border-color:var(--border-color); color:var(--text-primary);">
      <span data-i18n="portfolio_optimizer_error"></span>
    </div>
  `;
  applyTranslations();
}

function _renderPortfolioOptimizer(payload) {
  const pane = document.getElementById("fa-pane-portfolio-optimizer");
  if (!pane) return;

  if (payload?.is_empty) {
    renderFinancialAdvisorEmptyState("fa-pane-portfolio-optimizer");
    return;
  }

  const {
    health,
    diversification,
    concentration,
    expenseBaseline,
    scoreValue,
    scoreRing,
    allocationCardsHtml,
    recommendationsHtml,
    breakdownRows,
    opportunitiesHtml,
  } = _buildPortfolioOptimizerFragments(payload);

  pane.innerHTML = `
    <div class="portfolio-optimizer-wrap">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <div style="color:var(--text-secondary);" data-i18n="portfolio_optimizer_subtitle"></div>
        <div class="portfolio-optimizer-date">
          <span data-i18n="portfolio_optimizer_as_of"></span>
          <strong>${payload?.as_of || "-"}</strong>
        </div>
      </div>

      <div class="row g-3 mb-3">
        <div class="col-12 col-xl-3">
          <div class="portfolio-card portfolio-health-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_health_score"></div>
            <div class="portfolio-score-ring" style="background:${scoreRing};">
              <div class="portfolio-score-center">${Math.round(scoreValue)}</div>
            </div>
            <div class="portfolio-score-label" data-i18n="${health.label_key || "portfolio_optimizer_health_attention"}"></div>
            <div class="portfolio-score-footnote" data-i18n="${health.explanation_key || "portfolio_optimizer_health_note"}"></div>
          </div>
        </div>

        <div class="col-12 col-xl-9">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_allocation"></div>
            <div class="portfolio-allocation-grid">${allocationCardsHtml}</div>
          </div>
        </div>
      </div>

      <div class="row g-3 mb-3">
        <div class="col-12 col-lg-4">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_diversification_analysis"></div>
            <div class="portfolio-kv-list">
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_asset_classes_owned"></span><strong>${Number(diversification.asset_classes_owned || 0)}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_bank_accounts_used"></span><strong>${Number(diversification.bank_accounts_used || 0)}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_asset_concentration"></span><strong>${fmtPct(Number(diversification?.largest_asset_concentration?.percentage || 0))}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_bank_concentration"></span><strong>${diversification?.largest_bank_concentration?.bank_name ? faNameHtml(diversification.largest_bank_concentration.bank_name) : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_portfolio_allocation"></span><strong data-i18n="${diversification?.largest_portfolio_allocation?.label_key || diversification?.largest_asset_type || "portfolio_optimizer_asset_cash"}"></strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_currency_exposure"></span><strong>${diversification?.largest_currency_exposure?.code || t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_diversification_rating"></span><strong data-i18n="${diversification?.portfolio_diversification_rating || "portfolio_optimizer_diversification_moderate"}"></strong></div>
            </div>
          </div>
        </div>

        <div class="col-12 col-lg-4">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_ai_recommendations"></div>
            <div class="portfolio-rec-list">${recommendationsHtml}</div>
          </div>
        </div>

        <div class="col-12 col-lg-4">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_concentration_analysis"></div>
            <div class="portfolio-kv-list">
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_asset"></span><strong>${concentration?.largest_asset?.asset ? faNameHtml(concentration.largest_asset.asset) : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_bank"></span><strong>${concentration?.largest_bank?.bank_name ? faNameHtml(concentration.largest_bank.bank_name) : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_balance"></span><strong>${concentration?.largest_balance?.title || t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_highest_appreciating_asset"></span><strong>${concentration?.highest_appreciating_asset?.asset ? faNameHtml(concentration.highest_appreciating_asset.asset) : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_gain_amount"></span><strong>${concentration?.highest_appreciating_asset ? faMoney(concentration.highest_appreciating_asset.gain) : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_appreciation_pct"></span><strong>${concentration?.highest_appreciating_asset ? `${Number(concentration.highest_appreciating_asset.gain_pct || 0) >= 0 ? "+" : ""}${fmtPct(Number(concentration.highest_appreciating_asset.gain_pct || 0))}` : t("portfolio_optimizer_no_data", "No data available")}</strong></div>
              <div class="portfolio-kv-row"><span data-i18n="portfolio_optimizer_largest_concentration_pct"></span><strong>${fmtPct(Number(concentration?.largest_concentration_pct || 0))}</strong></div>
            </div>
            ${concentration?.warning ? `<div class="portfolio-warning" data-i18n="portfolio_optimizer_concentration_warning"></div>` : `<div class="portfolio-healthy" data-i18n="portfolio_optimizer_concentration_ok"></div>`}
          </div>
        </div>
      </div>

      <div class="row g-3 mb-3">
        <div class="col-12 col-lg-7">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_asset_breakdown"></div>
            <div class="table-responsive">
              <table class="table table-sm portfolio-table">
                <thead>
                  <tr>
                    <th data-i18n="portfolio_optimizer_col_asset"></th>
                    <th data-i18n="portfolio_optimizer_col_type"></th>
                    <th data-i18n="portfolio_optimizer_col_value"></th>
                    <th data-i18n="portfolio_optimizer_col_portfolio_pct"></th>
                    <th data-i18n="portfolio_optimizer_col_gain"></th>
                  </tr>
                </thead>
                <tbody>${breakdownRows}</tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="col-12 col-lg-5">
          <div class="portfolio-card h-100">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_allocation_chart"></div>
            <div class="portfolio-chart-wrap">
              <canvas id="portfolioAllocationChart"></canvas>
            </div>
            <div class="portfolio-chart-footnote" data-i18n="portfolio_optimizer_chart_note"></div>
          </div>
        </div>
      </div>

      <div class="row g-3">
        <div class="col-12">
          <div class="portfolio-card">
            <div class="portfolio-card-title" data-i18n="portfolio_optimizer_opportunities"></div>
            <div class="portfolio-opp-list">${opportunitiesHtml}</div>
            <div class="portfolio-baseline-row">
              <span><span data-i18n="portfolio_optimizer_avg_monthly_expenses"></span>: <strong>${faMoney(expenseBaseline.avg_monthly_expenses)}</strong></span>
              <span><span data-i18n="portfolio_optimizer_emergency_months"></span>: <strong>${expenseBaseline.emergency_fund_months == null ? "-" : fmtpresent(Number(expenseBaseline.emergency_fund_months))}</strong></span>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  applyTranslations();
  _drawPortfolioAllocationChart(payload);
}

async function loadPortfolioOptimizer(force = false) {
  if (_portfolioOptimizerData && !force) {
    _renderPortfolioOptimizer(_portfolioOptimizerData);
    _portfolioOptimizerLoaded = true;
    return;
  }

  _renderPortfolioOptimizerLoading();
  try {
    const response = await fetch("/api/financial-advisor/portfolio-optimizer/");
    if (!response.ok) {
      throw new Error("portfolio_optimizer_fetch_failed");
    }
    const payload = await response.json();
    _portfolioOptimizerData = payload;
    _renderPortfolioOptimizer(payload);
    _portfolioOptimizerLoaded = true;
  } catch (error) {
    _renderPortfolioOptimizerError();
  }
}
