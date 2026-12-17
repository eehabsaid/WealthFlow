"use strict";
// Goal Planning chart rendering
// This file is part of the financial_advisor module. Do not edit directly.

function _drawGoalTypeChart(payload) {
  const canvas = document.getElementById("goalPlanningTypeChart");
  if (!canvas || !window.Chart) return;

  _destroyChart("goalPlanningTypeChart");

  const direction = _pageDirection();
  const isRTL = direction === "rtl";
  const primaryText = "var(--text-primary)";
  const gridColor = "rgb(var(--pal-slate-64), 0.16)";

  const items = payload?.distribution?.by_type || [];
  const labels = items.map((item) => item.label || t("goal_planning_not_available"));
  const values = items.map((item) => Number(item.value_base || 0));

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
            "rgb(var(--pal-blue-64))",
            "rgb(var(--pal-green-58))",
            "rgb(var(--pal-yellow-61))",
            "rgb(var(--pal-violet-71))",
            "rgb(var(--pal-rose-74))",
            "rgb(var(--pal-blue-68-c))",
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
          position: "bottom",
          rtl: isRTL,
          reverse: isRTL,
          labels: {
            color: primaryText,
            boxWidth: 8,
            usePointStyle: true,
            pointStyle: "circle",
            textDirection: direction,
            padding: 14,
            font: { size: 12, weight: "600" },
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
              const total = values.reduce((sum, value) => sum + value, 0);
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
