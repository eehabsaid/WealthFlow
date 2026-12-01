"use strict";

// balance/overview.js — Overview tab renderer
// Renders: Currency Summary Cards + Total All Balances + Financial Intelligence
// Called by index.js with pre-fetched data. Zero API calls here.
// ════════════════════════════════════════════════════════════════════════════

const _CURRENCY_ICONS = {
  EGP: "bi-cash-coin",
  USD: "bi-currency-dollar",
  EUR: "bi-currency-euro",
  GBP: "bi-currency-pound",
  SAR: "bi-cash-stack",
  GOLD: "bi-gem",
};

function _currencyIcon(code) {
  return _CURRENCY_ICONS[String(code || "").toUpperCase()] || "bi-coin";
}

function toggleBalanceFormula(btn) {
  const box = document.getElementById("balFormulaBox");
  if (!box) return;
  const open = box.classList.toggle("is-collapsed") === false;
  btn.setAttribute("aria-expanded", open ? "true" : "false");
}

function renderBalanceOverview(data) {
  const pane = document.getElementById("bal-pane-overview");
  if (!pane) return;

  const {
    totals,
    terms,
    foreignValue,
    goldValue,
    grandTotal,
    netWorth,
    cashBase,
    forecastData,
    formulaDesc,
    grandTotalLabel,
  } = data;

  // Only currencies with a positive numeric amount get a card (gold included).
  // Compare as a number, never as the formatted string.
  const visibleCards = _currencies
    .map((cur) => {
      const lookupKey =
        cur.code === "GOLD" || cur.code === "Gold"
          ? totals.GOLD !== undefined
            ? "GOLD"
            : "Gold"
          : cur.code;
      return { cur, cardValue: Number(totals[lookupKey]) || 0 };
    })
    .filter((item) => item.cardValue > 0);

  const currencyCards = visibleCards
    .map(
      ({ cur, cardValue }) => `
            <div class="currency-card">
                <div class="cur-flag"><i class="bi ${_currencyIcon(cur.code)}"></i></div>
                <div class="cur-code" data-i18n="${cur.code}">${cur.code}</div>
                <div class="cur-amount num-fmt" data-value="${cardValue}">${fmt(cardValue)}</div>
            </div>`
    )
    .join("");

  const currencyCardsBlock = currencyCards
    ? `<div class="currency-grid mb-4">${currencyCards}</div>`
    : `<div class="kpi-card mb-4 bal-overview-empty text-center" id="balOverviewEmpty">
            <div class="kpi-label" data-i18n="balance_overview_empty_title">No balances yet</div>
            <div class="bal-empty-desc" data-i18n="balance_overview_empty_desc">Add an account balance and your currency cards will show up here.</div>
        </div>`;

  pane.innerHTML = `
        ${currencyCardsBlock}

        <div class="kpi-card mb-4 text-center balance-total-card">
            <div class="kpi-label" data-i18n="grand_total">${grandTotalLabel}</div>
            <div class="kpi-value balance-total-value num-fmtmoney" data-value="${grandTotal}">
                ${fmtMoney(grandTotal)} <span data-i18n="base_currency_code">${baseCurrencyCode()}</span>
            </div>
            <button type="button" class="info-toggle" aria-expanded="false" aria-controls="balFormulaBox" onclick="toggleBalanceFormula(this)">
                <i class="bi bi-info-circle"></i><span data-i18n="balance_how_calculated">How is this calculated?</span>
            </button>
            <div class="balance-formula-box is-collapsed" id="balFormulaBox">
                <div class="balance-formula" data-i18n="balance_formula_desc">${formulaDesc}</div>
                <div class="balance-formula">${terms.map((x) => `(<span class="num-fmt" data-value="${x.amount}">${fmt(x.amount)}</span> * <span class="num-fmt" data-value="${x.rate}">${fmt(x.rate)}</span>)`).join(" + ")} + <span class="num-fmt" data-value="${goldValue}">${fmt(goldValue)}</span></div>
                <div class="balance-formula">${terms.map((x) => `(<span class="num-fmt" data-value="${x.amount * x.rate}">${fmt(x.amount * x.rate)}</span>)`).join(" + ")} + (<span class="num-fmt" data-value="${goldValue}">${fmt(goldValue)}</span>)</div>
            </div>
        </div>

        <div class="kpi-card mb-4 fi-intelligence-card">
            <div class="kpi-label" data-i18n="financial_intelligence">Financial Intelligence</div>
            <div class="fi-metric-card-grid">
                <div class="fi-metric-tile fi-priority">
                    <div class="fi-metric-icon"><i class="bi bi-gem"></i></div>
                    <div class="fi-metric-title" data-i18n="net_worth">Net Worth</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${netWorth}">${fmtMoney(netWorth)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile fi-priority">
                    <div class="fi-metric-icon"><i class="bi bi-piggy-bank"></i></div>
                    <div class="fi-metric-title" data-i18n="liquid_cash">Liquid Cash</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.cash_balance || 0}">${fmtMoney(forecastData.cash_balance || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-bank"></i></div>
                    <div class="fi-metric-title" data-i18n="certificate_investments">Certificate Investments</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.certificate_balance || 0}">${fmtMoney(forecastData.certificate_balance || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-cash"></i></div>
                    <div class="fi-metric-title" data-i18n="liquid_base_cash">Liquid Cash</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${cashBase}">${fmtMoney(cashBase)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-globe2"></i></div>
                    <div class="fi-metric-title" data-i18n="foreign_currency_value">Foreign Currency Value</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${foreignValue}">${fmtMoney(foreignValue)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-award"></i></div>
                    <div class="fi-metric-title" data-i18n="gold_value">Gold Value</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${goldValue}">${fmtMoney(goldValue)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile fi-priority">
                    <div class="fi-metric-icon"><i class="bi bi-person-badge"></i></div>
                    <div class="fi-metric-title" data-i18n="monthly_salary">Monthly Salary</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.monthly_salary || 0}">${fmtMoney(forecastData.monthly_salary || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-building"></i></div>
                    <div class="fi-metric-title" data-i18n="certificate_income">Certificate Income</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.monthly_certificate_income || 0}">${fmtMoney(forecastData.monthly_certificate_income || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-house"></i></div>
                    <div class="fi-metric-title" data-i18n="monthly_rental_income">Rental Income</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.monthly_rental_income || 0}">${fmtMoney(forecastData.monthly_rental_income || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-pie-chart"></i></div>
                    <div class="fi-metric-title" data-i18n="income_dependency">Income Dependency</div>
                    <div class="fi-metric-main"><span class="num-fmt" data-value="${forecastData.certificate_income_ratio || 0}">${fmt(forecastData.certificate_income_ratio || 0)}</span>%</div>
                    <div class="fi-metric-sub" data-i18n="certificate_income">Certificate Income</div>
                </div>
                <div class="fi-metric-tile fi-priority fi-expense-tile">
                    <div class="fi-metric-icon"><i class="bi bi-receipt"></i></div>
                    <div class="fi-metric-title" data-i18n="monthly_expenses">Monthly Expenses</div>
                    <div class="fi-metric-main num-fmtmoney" data-value="${forecastData.avg_monthly_expenses || 0}">${fmtMoney(forecastData.avg_monthly_expenses || 0)}</div>
                    <div class="fi-metric-sub" data-i18n="base_currency_code">${baseCurrencyCode()}</div>
                </div>
                <div class="fi-metric-tile">
                    <div class="fi-metric-icon"><i class="bi bi-shield-check"></i></div>
                    <div class="fi-metric-title" data-i18n="cash_coverage">Cash Coverage</div>
                    <div class="fi-metric-main"><span class="num-fmt" data-value="${forecastData.cash_coverage_months || 0}">${fmt(forecastData.cash_coverage_months || 0)}</span></div>
                    <div class="fi-metric-sub" data-i18n="months">Months</div>
                </div>
            </div>
        </div>
    `;
}
