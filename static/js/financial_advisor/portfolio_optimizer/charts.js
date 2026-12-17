"use strict";
// Portfolio Optimizer chart rendering
// This file is part of the financial_advisor module. Do not edit directly.

function _drawPortfolioAllocationChart(payload) {
  const canvasId = "portfolioAllocationChart";
  const canvas = document.getElementById(canvasId);
  if (!canvas || !window.Chart) return;

  _destroyChart(canvasId);

  const direction = _pageDirection();
  const isRTL = direction === "rtl";
  const primaryText = "var(--text-primary)";
  const gridColor = "rgb(var(--pal-slate-64), 0.16)";

  const labels = (payload?.allocation_chart?.labels || []).map((labelKey) => t(labelKey, labelKey));
  const values = payload?.allocation_chart?.values || [];

  new Chart(canvas, {
    type: "doughnut",
    data: {
      labels,
      datasets: [
        {
          data: values,
          borderColor: "rgb(var(--pal-navy-12), 0.9)",
          borderWidth: 2,
          backgroundColor: [
            "rgb(var(--pal-green-58))",
            "rgb(var(--pal-blue-64))",
            "rgb(var(--pal-violet-71))",
            "rgb(var(--pal-yellow-61))",
            "rgb(var(--pal-green-55))",
            "rgb(var(--pal-blue-68-c))",
            "rgb(var(--pal-violet-74))",
          ],
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "62%",
      plugins: {
        legend: {
          position: "right",
          rtl: isRTL,
          reverse: isRTL,
          labels: {
            color: primaryText,
            boxWidth: 12,
            usePointStyle: true,
            pointStyle: "circle",
            textDirection: direction,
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
            label: (ctx) => {
              const total = values.reduce((sum, x) => sum + Number(x || 0), 0);
              const raw = Number(ctx.raw || 0);
              const pct = total > 0 ? (raw / total) * 100 : 0;
              return `${ctx.label}: ${fmt(raw)} (${fmtPct(pct)})`;
            },
          },
        },
      },
    },
  });
}
