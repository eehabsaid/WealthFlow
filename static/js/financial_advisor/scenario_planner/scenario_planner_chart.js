"use strict";
// Scenario Planner Multi-Series Chart Module
// This file is part of the financial_advisor module. Do not edit directly.

(function () {
  const COLOR_PALETTE = [
    { border: "rgb(var(--pal-blue-53))", bg: "rgb(var(--pal-blue-53), 0.12)" }, // Blue / Primary
    { border: "rgb(var(--pal-amber-70))", bg: "rgb(var(--pal-amber-70), 0.12)" }, // Yellow
    { border: "rgb(var(--pal-rose-65))", bg: "rgb(var(--pal-rose-65), 0.12)" }, // Red
    { border: "rgb(var(--pal-green-42))", bg: "rgb(var(--pal-green-42), 0.12)" }, // Green
    { border: "rgb(var(--pal-purple-65))", bg: "rgb(var(--pal-purple-65), 0.12)" }, // Purple
  ];

  function _renderScenarioPlannerChart(payload) {
    const canvas = document.getElementById("scenarioPlannerChart");
    if (!canvas || !window.Chart) return;

    if (typeof _destroyChart === "function") {
      _destroyChart("scenarioPlannerChart");
    } else {
      const existing = Chart.getChart(canvas);
      if (existing) existing.destroy();
    }

    const direction = typeof _pageDirection === "function" ? _pageDirection() : "ltr";
    const isRTL = direction === "rtl";
    const primaryText = "var(--text-primary)";
    const secondaryText = "var(--text-secondary)";
    const gridColor = "rgb(var(--pal-slate-64), 0.16)";

    canvas.setAttribute("dir", direction);
    canvas.style.direction = direction;

    const rawMonthLabels = payload.month_labels || [];
    const monthLabels = rawMonthLabels.map((lbl) => {
      if (!lbl || lbl === "Current" || lbl === "current") {
        return typeof t === "function" ? t("wealth_growth_current", "Current") : "Current";
      }
      return typeof formatDate === "function" ? formatDate(lbl) : lbl;
    });

    const datasets = [];

    // Baseline dataset (dashed line)
    const baseObj = payload.baseline || {};
    const basePoints = (baseObj.series || []).map((pt) => Number(pt.net_worth || 0));
    const baselineLabel =
      typeof t === "function" ? t("scenario_planner_baseline_label", "Baseline") : "Baseline";

    datasets.push({
      label: baselineLabel,
      data: basePoints,
      borderColor: "rgb(var(--pal-slate-64), 0.8)",
      backgroundColor: "rgb(var(--pal-slate-64), 0.05)",
      borderDash: [5, 5],
      borderWidth: 2,
      tension: 0.3,
      pointRadius: 3,
      pointHoverRadius: 6,
    });

    // N Scenario datasets
    const scenarios = payload.scenarios || [];
    scenarios.forEach((sc, idx) => {
      const palette = COLOR_PALETTE[idx % COLOR_PALETTE.length];
      const pts = (sc.series || []).map((pt) => Number(pt.net_worth || 0));

      datasets.push({
        label: window.SP.name(sc),
        data: pts,
        borderColor: palette.border,
        backgroundColor: palette.bg,
        borderWidth: 2.5,
        tension: 0.3,
        pointRadius: 4,
        pointHoverRadius: 7,
        fill: idx === 0,
      });
    });

    new Chart(canvas, {
      type: "line",
      data: {
        labels: monthLabels,
        datasets: datasets,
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
            position: "top",
            rtl: isRTL,
            reverse: isRTL,
            labels: {
              color: primaryText,
              usePointStyle: true,
              pointStyle: "circle",
              boxWidth: 10,
              padding: 16,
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
            padding: 12,
            callbacks: {
              title: function (items) {
                if (!items || !items.length) return "";
                const raw = items[0].label || "";
                if (
                  raw === "Current" ||
                  raw === "current" ||
                  raw ===
                    (typeof t === "function" ? t("wealth_growth_current", "Current") : "Current")
                ) {
                  return typeof t === "function"
                    ? t("wealth_growth_current", "Current")
                    : "Current";
                }
                return typeof formatDate === "function" ? formatDate(raw) : raw;
              },
              label: function (ctx) {
                const val = Number(ctx.raw || 0);
                const moneyStr =
                  typeof fmtpresent === "function" ? fmtpresent(val) : val.toLocaleString();
                return `${ctx.dataset.label}: ${moneyStr}`;
              },
            },
          },
        },
        scales: {
          x: {
            reverse: isRTL,
            ticks: { color: secondaryText, font: { size: 11 } },
            grid: { color: gridColor },
          },
          y: {
            position: isRTL ? "right" : "left",
            ticks: {
              color: secondaryText,
              font: { size: 11 },
              callback: function (val) {
                return typeof fmtpresent === "function" ? fmtpresent(val) : val.toLocaleString();
              },
            },
            grid: { color: gridColor },
          },
        },
      },
      plugins: window.SharedCrosshairPlugin ? [window.SharedCrosshairPlugin] : [],
    });
  }

  window._renderScenarioPlannerChart = _renderScenarioPlannerChart;
})();
