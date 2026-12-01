"use strict";

// Dashboard (employment / salary summary). Chart code lives in dashboard_chart.js.

function wfApplyDataColors(root) {
  (root || document).querySelectorAll("[data-color]").forEach((el) => {
    const c = readableChartColor(el.getAttribute("data-color"));
    el.style.backgroundColor = c;
  });
}

function kpiCard(label, value, icon, tone, cols) {
  const titleText = typeof t === "function" ? t(label, label) : label;
  return `
        <div class="${cols || "col-6 col-lg-3"}">
            <div class="kpi-card">
                <div class="kpi-head">
                    <i class="bi ${icon} tone-${tone}"></i>
                    <div class="kpi-label" data-i18n="${label}">${titleText}</div>
                </div>
                <div class="kpi-value tone-${tone}">${value}</div>
            </div>
        </div>`;
}

function _dashboardRows(companies) {
  return companies
    .map(
      (c) => `
        <tr>
            <td>
                <span class="entity-dot" data-color="${wfEsc(c.color_hex)}"></span>
                ${wfEsc(c.display_name)}
                ${c.group_name ? `<span class="group-badge">${wfEsc(c.group_name)}</span>` : ""}
            </td>
            <td>${c.years.length > 0 ? `${c.years[0]} – ${c.years[c.years.length - 1]}` : "—"}</td>
            <td>${c.total_months}</td>
            <td class="text-end">${fmt(c.total_expected)}</td>
            <td class="text-end amt-positive">${fmt(c.total_paid)}</td>
            <td class="text-end ${amtClass(c.total_remaining)}">${fmt(c.total_remaining)}</td>
        </tr>`
    )
    .join("");
}

function _dashboardTable(data, g, sumRemaining) {
  return `
            <div class="surface-panel surface-panel--flush">
                <div class="table-container">
                <table class="data-table">
                    <thead><tr>
                        <th data-i18n="company">Company</th>
                        <th data-i18n="years">Years</th>
                        <th data-i18n="work_months">Months</th>
                        <th class="text-end" data-i18n="salary_expected">Net</th>
                        <th class="text-end" data-i18n="salary_paid">Paid</th>
                        <th class="text-end" data-i18n="salary_remaining">Remaining</th>
                    </tr></thead>
                    <tbody>${_dashboardRows(data.companies)}</tbody>
                    <tfoot><tr class="total-row">
                        <td colspan="2" data-i18n="grand_total">Grand Total</td>
                        <td>${g.total_months}</td>
                        <td class="text-end">${fmt(g.total_expected)}</td>
                        <td class="text-end">${fmt(g.total_paid)}</td>
                        <td class="text-end">${fmt(sumRemaining)}</td>
                    </tr></tfoot>
                </table>
                </div>
            </div>`;
}

async function renderDashboard() {
  const mc = document.getElementById("main-content");
  mc.innerHTML =
    '<div class="spinner-overlay"><div class="spinner-border text-primary"></div></div>';

  const res = await fetch("/api/salary/summary/");
  const data = await res.json();
  const g = data.grand_total;
  const sumRemaining = data.companies.reduce((sum, c) => sum + c.total_remaining, 0);
  const avgPerMonth = g.total_months > 0 ? g.total_paid / g.total_months : 0;

  try {
    mc.innerHTML = `
            <div class="page-header">
                <div><div class="page-title"><i class="bi bi-speedometer2"></i><span data-i18n="dashboard">Dashboard</span></div></div>
                <div class="page-actions">
                    <button class="btn-primary-custom" onclick="window.location.href='/api/export/excel/'">
                        <i class="bi bi-file-earmark-excel"></i>
                        <span data-i18n="download_excel"></span>
                    </button>
                </div>
            </div>

            <div class="row g-3 mb-4 kpi-row-5">
                ${kpiCard("kpi_total_earned", fmt(g.total_expected), "bi-cash-stack", "primary", "col-6 col-xl")}
                ${kpiCard("kpi_total_paid", fmt(g.total_paid), "bi-check-circle", "positive", "col-6 col-xl")}
                ${kpiCard("kpi_total_remaining", fmt(sumRemaining), "bi-hourglass-split", sumRemaining > 0 ? "negative" : "muted", "col-6 col-xl")}
                ${kpiCard("kpi_work_months", fmtInt(g.total_months), "bi-calendar3", "warning", "col-6 col-xl")}
                ${kpiCard("kpi_avg_per_month", fmt(Math.round(avgPerMonth * 100) / 100), "bi-graph-up-arrow", "primary", "col-12 col-xl")}
            </div>

            <div class="row g-3 mb-4">
                <div class="col-12 col-lg-6">
                    <div class="surface-panel chart-panel">
                        <div class="chart-panel__title" data-i18n="dash_share_title">Share of total paid</div>
                        <div class="chart-box"><canvas id="salaryChart"></canvas></div>
                        <ul class="chart-legend" id="salaryLegend"></ul>
                    </div>
                </div>
                <div class="col-12 col-lg-6">
                    <div class="surface-panel chart-panel">
                        <div class="chart-panel__title" data-i18n="dash_paid_per_year">Paid per year</div>
                        <div class="chart-box"><canvas id="salaryYearChart"></canvas></div>
                    </div>
                </div>
            </div>
            ${_dashboardTable(data, g, sumRemaining)}`;

    applyTranslations();
    wfApplyDataColors(mc);
    drawDashboardChart(data.companies, g.total_paid);
    drawPaidPerYearChart(data.paid_by_year || []);
    _renderDashboardEnhancements();
  } catch (err) {
    mc.innerHTML = '<div class="alert alert-danger">Error loading dashboard. Check console.</div>';
  }
}

// ════════════════════════════════════════════════════════════════════════════
// SALARY PAGE (per company)
// ════════════════════════════════════════════════════════════════════════════
