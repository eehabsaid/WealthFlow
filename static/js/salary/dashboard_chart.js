"use strict";

// Dashboard charts: share-of-total (horizontal) + paid-per-year trend.
// One colour per company: the same readableChartColor(color_hex) feeds the bar, the legend swatch and the table dot.

let _dashShareChart = null;
let _dashYearChart = null;

function drawDashboardChart(companies, totalPaid) {
  const canvas = document.getElementById("salaryChart");
  if (!canvas) return;
  if (_dashShareChart) _dashShareChart.destroy();

  const rows = companies
    .filter((c) => c.total_paid > 0)
    .map((c) => ({
      name: c.display_name,
      paid: c.total_paid,
      share: totalPaid > 0 ? (c.total_paid / totalPaid) * 100 : 0,
      color: readableChartColor(c.color_hex),
    }))
    .sort((a, b) => b.paid - a.paid);
  const theme = chartTheme();

  const legend = document.getElementById("salaryLegend");
  if (legend) {
    legend.innerHTML = rows
      .map(
        (r) =>
          `<li><span class="entity-dot" data-color="${wfEsc(r.color)}"></span>${wfEsc(r.name)}<b>${fmtPct(r.share, 1)}</b></li>`
      )
      .join("");
    wfApplyDataColors(legend);
  }

  _dashShareChart = new Chart(canvas, {
    type: "bar",
    data: {
      labels: rows.map((r) => r.name),
      datasets: [
        {
          data: rows.map((r) => r.share),
          backgroundColor: rows.map((r) => r.color),
          borderRadius: 4,
          maxBarThickness: 22,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => ` ${fmt(rows[ctx.dataIndex].paid)} (${fmtPct(ctx.parsed.x, 1)})`,
          },
        },
      },
      scales: {
        x: {
          min: 0,
          max: 100,
          ticks: {
            color: theme.text,
            callback: (v) => `${localizeDigits(v)}${isArabicUI() ? "٪" : "%"}`,
          },
          grid: { color: theme.grid },
        },
        y: { ticks: { color: theme.text }, grid: { display: false } },
      },
    },
  });
}

function drawPaidPerYearChart(series) {
  const canvas = document.getElementById("salaryYearChart");
  if (!canvas) return;
  if (_dashYearChart) _dashYearChart.destroy();
  const theme = chartTheme();
  const accent = chartPalette()[0];
  _dashYearChart = new Chart(canvas, {
    type: "bar",
    data: {
      labels: series.map((s) => String(s.year)),
      datasets: [
        {
          data: series.map((s) => s.paid),
          backgroundColor: accent,
          borderRadius: 4,
          maxBarThickness: 28,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: (ctx) => ` ${fmt(ctx.parsed.y)}` } },
      },
      scales: {
        x: {
          ticks: { color: theme.text, maxRotation: 0, autoSkip: true },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          ticks: {
            color: theme.text,
            callback: (v) => (v >= 1e6 ? `${v / 1e6}M` : v >= 1e3 ? `${v / 1e3}K` : v),
          },
          grid: { color: theme.grid },
        },
      },
    },
  });
}
