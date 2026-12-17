"use strict";
// Portfolio optimizer HTML fragment builder
// This file is part of the financial_advisor module. Do not edit directly.

function _buildPortfolioOptimizerFragments(payload) {
  const health = payload?.health || {};
  const allocation = payload?.allocation || {};
  const diversification = payload?.diversification || {};
  const recommendations = payload?.recommendations || [];
  const breakdown = payload?.asset_breakdown || [];
  const concentration = payload?.concentration || {};
  const opportunities = payload?.opportunities || [];
  const expenseBaseline = payload?.expense_baseline || {};
  const cards = (allocation.cards || []).filter((card) => card.key !== "banks");

  const scoreValue = faNumOrNull(health.score);
  const scoreRing = `conic-gradient(rgb(var(--pal-green-49-b)) ${Math.max(0, Math.min(100, scoreValue))}%, rgb(var(--pal-slate-64), 0.2) 0)`;

  const allocationCardsHtml = cards
    .map(
      (card) => `
    <div class="portfolio-allocation-card ${_portfolioStatusClass(card.status)}">
      <div class="portfolio-allocation-title" data-i18n="${card.label_key}"></div>
      <div class="portfolio-allocation-value">${faMoney(card.value)}</div>
      <div class="portfolio-allocation-pct">${faPct(card.percentage)}</div>
      <div class="portfolio-allocation-range">
        <span data-i18n="portfolio_optimizer_recommended"></span>
        <span>${faPct(card.recommended_min)} - ${faPct(card.recommended_max)}</span>
      </div>
      <div class="portfolio-allocation-status ${_portfolioStatusClass(card.status)}" data-i18n="${card.status_key}"></div>
    </div>
  `
    )
    .join("");

  const recommendationsHtml = recommendations
    .map(
      (item) => `
    <div class="portfolio-rec-item">
      <div class="portfolio-rec-text" data-i18n="${item.key}"></div>
      <span class="portfolio-severity-badge ${_portfolioSeverityClass(item.severity)}" data-i18n="${item.severity_key}"></span>
    </div>
  `
    )
    .join("");

  const breakdownRows = breakdown.length
    ? breakdown
        .map(
          (item) => `
      <tr>
        <td>${item.asset || t("portfolio_optimizer_no_data", "No data available")}</td>
        <td>${item.type || "-"}</td>
        <td>${faMoney(item.value)}</td>
        <td>${faPct(item.portfolio_pct)}</td>
        <td class="${Number(item.gain || 0) >= 0 ? "portfolio-gain-up" : "portfolio-gain-down"}">${Number(item.gain || 0) >= 0 ? "+" : ""}${faMoney(item.gain)}</td>
      </tr>
    `
        )
        .join("")
    : `<tr><td colspan="5" class="text-center" data-i18n="portfolio_optimizer_empty_assets"></td></tr>`;

  const opportunitiesHtml = opportunities.length
    ? opportunities
        .map(
          (item) => `
      <div class="portfolio-opp-item">
        <div>
          <div class="portfolio-opp-title" data-i18n="${item.key}"></div>
          <div class="portfolio-opp-impact" data-i18n="${item.impact_key}"></div>
        </div>
        <span class="portfolio-severity-badge ${_portfolioSeverityClass(item.severity)}" data-i18n="${item.severity_key}"></span>
      </div>
    `
        )
        .join("")
    : `<div class="portfolio-empty-state" data-i18n="portfolio_optimizer_no_opportunities"></div>`;

  return {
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
  };
}
