"use strict";

function drawIncomeExpenseChart(income, expense) {
  const canvas = document.getElementById("chartIncomeExpense");
  if (!canvas) return;
  const existing = Chart.getChart(canvas);
  if (existing) existing.destroy();
  new Chart(canvas, {
    type: "bar",
    data: {
      labels: ["Income", "Expenses", "Net Savings"],
      datasets: [
        {
          data: [income, expense, Math.max(0, income - expense)],
          backgroundColor: [
            "rgb(var(--pal-green-39), 0.8)",
            "rgb(var(--pal-rose-60), 0.8)",
            "rgb(var(--pal-indigo-67), 0.8)",
          ],
          borderColor: [
            "rgb(var(--pal-green-39))",
            "rgb(var(--pal-rose-60))",
            "rgb(var(--pal-indigo-67))",
          ],
          borderWidth: 1.5,
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: { label: (ctx) => " " + fmt(ctx.parsed.y) + " " + baseCurrencyCode() },
          padding: 10,
          cornerRadius: 8,
        },
      },
      scales: {
        x: {
          ticks: { color: "rgb(var(--pal-slate-65))", font: { family: "Inter, sans-serif" } },
          grid: { display: false },
        },
        y: {
          ticks: {
            color: "rgb(var(--pal-slate-65))",
            font: { family: "Inter, sans-serif" },
            callback: (v) => fmt(v),
          },
          grid: { color: "rgb(var(--pal-slate-65), 0.12)" },
        },
      },
    },
  });
}

function drawCategoryChart(byCat) {
  const canvas = document.getElementById("chartCategories");
  if (!canvas) return;
  const existing = Chart.getChart(canvas);
  if (existing) existing.destroy();
  const legend = document.getElementById("chartCategoriesLegend");
  if (legend) legend.innerHTML = "";
  if (!byCat.length) return;
  const colors = byCat.map((c) => readableChartColor(c.color));
  const sum = byCat.reduce((a, c) => a + c.total, 0) || 1;
  if (legend) {
    legend.innerHTML = byCat
      .map(
        (c, i) =>
          `<li><span class="entity-dot" data-color="${wfEsc(colors[i])}"></span>${wfEsc(c.name)}<b>${fmtPct((c.total / sum) * 100, 1)}</b></li>`
      )
      .join("");
    if (typeof wfApplyDataColors === "function") wfApplyDataColors(legend);
  }
  new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: byCat.map((c) => c.name),
      datasets: [
        {
          data: byCat.map((c) => c.total),
          backgroundColor: colors,
          borderColor: colors,
          borderWidth: 1,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: { label: (ctx) => " " + fmt(ctx.parsed) + " " + baseCurrencyCode() },
        },
      },
    },
  });
}

function drawTrendChart(monthly) {
  const canvas = document.getElementById("chartTrend");
  if (!canvas) return;
  const existing = Chart.getChart(canvas);
  if (existing) existing.destroy();
  const MONTH_ABBR = REPORT_MONTH_I18N_KEYS.map((key) => t(key));
  new Chart(canvas, {
    type: "line",
    data: {
      labels: MONTH_ABBR,
      datasets: [
        {
          label: "Expenses",
          data: monthly.map((m) => m.total),
          borderColor: "rgb(var(--pal-rose-60))",
          backgroundColor: "rgb(var(--pal-rose-60), 0.08)",
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointBackgroundColor: "rgb(var(--pal-rose-60))",
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          labels: { color: "rgb(var(--pal-slate-65))", font: { family: "Inter, sans-serif" } },
        },
        tooltip: {
          callbacks: { label: (ctx) => " " + fmt(ctx.parsed.y) + " " + baseCurrencyCode() },
          padding: 10,
          cornerRadius: 8,
        },
      },
      scales: {
        x: {
          ticks: { color: "rgb(var(--pal-slate-65))", font: { family: "Inter, sans-serif" } },
          grid: { display: false },
        },
        y: {
          ticks: {
            color: "rgb(var(--pal-slate-65))",
            font: { family: "Inter, sans-serif" },
            callback: (v) => fmt(v),
          },
          grid: { color: "rgb(var(--pal-slate-65), 0.12)" },
        },
      },
    },
    plugins: window.SharedCrosshairPlugin ? [window.SharedCrosshairPlugin] : [],
  });
}

// ════════════════════════════════════════════════════════════════════════════
// PDF GENERATION
// ════════════════════════════════════════════════════════════════════════════

function repKPI(label, value, icon, accent, bg) {
  const translatedLabel = t(
    label,
    label.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())
  );
  return `<div class="col-6 col-lg-3">
    <div class="kpi-card h-100" style="--kpi-accent:${accent};--kpi-bg:${bg}">
      <div class="kpi-icon"><i class="bi ${icon}"></i></div>
      <div class="kpi-label" data-i18n="${label}">${translatedLabel}</div>
      <div class="kpi-value">${value}</div>
    </div></div>`;
}
