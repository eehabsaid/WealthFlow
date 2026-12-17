"use strict";

function filterTimeseries(list, timeframe) {
  if (!list || !list.length) return [];
  if (timeframe === "ALL") return list;
  const countMap = { "7D": 7, "30D": 30, "90D": 90 };
  const limit = countMap[timeframe] || 30;
  return list.slice(-limit);
}

function buildPerformanceChart({ canvasId, label, timeseries, valueKey, labelKey, mainColor }) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !window.Chart) return null;

  const existingChart = Chart.getChart(canvas);
  if (existingChart) existingChart.destroy();

  const labels = timeseries.map((item) => item[labelKey] || "");
  const values = timeseries.map((item) => item[valueKey] || 0);

  const maShortSeries = timeseries.map((item) => item.ma_short ?? null);
  const maLongSeries = timeseries.map((item) => item.ma_long ?? null);

  const textColor = "var(--text-secondary)";

  const ctx = canvas.getContext("2d");
  const gradient = ctx.createLinearGradient(0, 0, 0, 260);
  gradient.addColorStop(0, themeColorAlpha(mainColor, 0.25));
  gradient.addColorStop(1, themeColorAlpha(mainColor, 0));

  return new Chart(canvas, {
    type: "line",
    data: {
      labels: labels,
      datasets: [
        {
          label: label,
          data: values,
          borderColor: mainColor,
          backgroundColor: gradient,
          borderWidth: 2,
          tension: 0.3,
          fill: true,
          pointRadius: values.length > 40 ? 0 : 2,
          pointHoverRadius: 5,
        },
        {
          label: "MA Short (7D)",
          data: maShortSeries,
          borderColor: "rgb(var(--pal-amber-50-b), 0.9)",
          borderWidth: 1.5,
          borderDash: [5, 5],
          pointRadius: 0,
          fill: false,
        },
        {
          label: "MA Long (30D)",
          data: maLongSeries,
          borderColor: "rgb(var(--pal-cyan-43), 0.9)",
          borderWidth: 1.5,
          borderDash: [3, 3],
          pointRadius: 0,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: "index",
        intersect: false,
      },
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          padding: 10,
          backgroundColor: "rgb(var(--pal-navy-11-b), 0.9)",
          titleColor: "rgb(var(--pal-slate-98-b))",
          bodyColor: "rgb(var(--pal-slate-98-b))",
          borderColor: "rgba(255, 255, 255, 0.1)",
          borderWidth: 1,
          callbacks: {
            label: function (context) {
              let val = context.parsed.y;
              return `${context.dataset.label}: ${typeof fmtpresent === "function" ? fmtpresent(val) : val.toLocaleString()}`;
            },
          },
        },
      },
      scales: {
        x: {
          grid: {
            color: "rgba(255,255,255,0.05)",
          },
          ticks: {
            color: textColor,
            maxTicksLimit: 8,
            font: { size: 10 },
          },
        },
        y: {
          grid: {
            color: "rgba(255,255,255,0.05)",
          },
          ticks: {
            color: textColor,
            font: { size: 10 },
            callback: function (val) {
              return typeof fmtpresent === "function" ? fmtpresent(val) : val.toLocaleString();
            },
          },
        },
      },
    },
  });
}

function renderGoldChart(goldObj, goldTimeframe) {
  const rawList = goldObj.timeseries || [];
  const filtered = filterTimeseries(rawList, goldTimeframe);
  return buildPerformanceChart({
    canvasId: "fa-gold-performance-chart",
    label: `24K Gold Price (${goldObj.currency || baseCurrencyCode()})`,
    timeseries: filtered,
    valueKey: "carat_24k",
    labelKey: "date",
    mainColor: "rgb(var(--pal-violet-66))",
  });
}

function renderCurrencyChart(currObj, currencyTimeframe, selectedCurrency) {
  const rawList = currObj.timeseries || [];
  const filtered = filterTimeseries(rawList, currencyTimeframe);
  return buildPerformanceChart({
    canvasId: "fa-currency-performance-chart",
    label: `${selectedCurrency}/${baseCurrencyCode()}`,
    timeseries: filtered,
    valueKey: "mid_rate",
    labelKey: "date",
    mainColor: "rgb(var(--pal-violet-66))",
  });
}

window.filterTimeseries = filterTimeseries;
window.buildPerformanceChart = buildPerformanceChart;
window.renderGoldChart = renderGoldChart;
window.renderCurrencyChart = renderCurrencyChart;
