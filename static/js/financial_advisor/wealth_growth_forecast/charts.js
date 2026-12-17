"use strict";
// Wealth Growth Forecast chart rendering
// This file is part of the financial_advisor module. Do not edit directly.

function _drawWealthGrowthChart(data) {
  const canvas = document.getElementById("wealthGrowthChart");
  if (!canvas || !window.Chart) return;

  _destroyChart("wealthGrowthChart");

  const direction = _pageDirection();
  const isRTL = direction === "rtl";
  const primaryText = "var(--text-primary)";
  const secondaryText = "var(--text-secondary)";
  const gridColor = "rgb(var(--pal-slate-64), 0.16)";

  canvas.setAttribute("dir", direction);
  canvas.style.direction = direction;
  const chartWrapper = canvas.parentElement;
  if (chartWrapper) {
    chartWrapper.setAttribute("dir", direction);
  }

  const rawLabels = data.month_labels || [];
  const labels = rawLabels.map((lbl) => {
    if (!lbl || lbl === "Current" || lbl === "current") {
      return typeof t === "function" ? t("wealth_growth_current", "Current") : "Current";
    }
    return typeof formatDate === "function" ? formatDate(lbl) : lbl;
  });

  const series = data.series || {};
  const conservative = (series.conservative?.points || []).map((p) => p.net_worth);
  const expected = (series.expected?.points || []).map((p) => p.net_worth);
  const optimistic = (series.optimistic?.points || []).map((p) => p.net_worth);

  new Chart(canvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: t("wealth_growth_scenario_conservative", "Conservative"),
          data: conservative,
          borderColor: "rgb(var(--pal-gray-46))",
          backgroundColor: "rgb(var(--pal-gray-46), 0.12)",
          tension: 0.3,
          pointRadius: 2,
          borderWidth: 2,
        },
        {
          label: t("wealth_growth_scenario_expected", "Expected"),
          data: expected,
          borderColor: "rgb(var(--pal-blue-53))",
          backgroundColor: "rgb(var(--pal-blue-53), 0.12)",
          tension: 0.3,
          pointRadius: 2,
          borderWidth: 2,
        },
        {
          label: t("wealth_growth_scenario_optimistic", "Optimistic"),
          data: optimistic,
          borderColor: "rgb(var(--pal-green-46))",
          backgroundColor: "rgb(var(--pal-green-46), 0.12)",
          tension: 0.3,
          pointRadius: 2,
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          rtl: isRTL,
          reverse: isRTL,
          labels: {
            color: primaryText,
            textDirection: direction,
            usePointStyle: true,
            pointStyle: "rectRounded",
            boxWidth: 12,
          },
        },
        tooltip: {
          rtl: isRTL,
          textDirection: direction,
          titleColor: primaryText,
          bodyColor: primaryText,
          backgroundColor: "rgb(var(--pal-navy-12), 0.96)",
          borderColor: gridColor,
          borderWidth: 1,
          callbacks: {
            title: (items) => {
              if (!items || !items.length) return "";
              const raw = items[0].label || "";
              if (
                raw === "Current" ||
                raw === "current" ||
                raw ===
                  (typeof t === "function" ? t("wealth_growth_current", "Current") : "Current")
              ) {
                return typeof t === "function" ? t("wealth_growth_current", "Current") : "Current";
              }
              return typeof formatDate === "function" ? formatDate(raw) : raw;
            },
            label: (ctx) => `${ctx.dataset.label}: ${fmt(ctx.raw)}`,
          },
        },
      },
      scales: {
        x: {
          reverse: isRTL,
          ticks: { color: secondaryText, textDirection: direction },
          grid: { color: gridColor },
        },
        y: {
          position: isRTL ? "right" : "left",
          ticks: { color: secondaryText, align: isRTL ? "end" : "start" },
          grid: { color: gridColor },
        },
      },
    },
    plugins: window.SharedCrosshairPlugin ? [window.SharedCrosshairPlugin] : [],
  });
}
