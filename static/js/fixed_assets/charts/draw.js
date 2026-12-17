"use strict";
// Fixed assets chart drawing utilities
// This file is part of the fixed_assets module. Do not edit directly.

function drawFixedAssetsDashboardCharts(metrics) {
  drawFixedAssetsDoughnutChart(
    "fixedAssetsAllocationChart",
    metrics.allocation.map((item) => item.label),
    metrics.allocation.map((item) => item.value)
  );
  drawFixedAssetsDoughnutChart(
    "fixedAssetsTypeChart",
    metrics.typeDistribution.map((item) => item.label),
    metrics.typeDistribution.map((item) => item.value)
  );
  drawFixedAssetsDoughnutChart(
    "fixedAssetsPortfolioChart",
    metrics.portfolioDistribution.map((item) => item.label),
    metrics.portfolioDistribution.map((item) => item.value)
  );
  drawFixedAssetsLineChart("fixedAssetsGrowthChart", metrics.growthSeries.labels, [
    {
      label: t("total_purchase_value"),
      data: metrics.growthSeries.purchaseValues,
      color: "rgb(var(--pal-blue-53))",
    },
    {
      label: t("current_market_value"),
      data: metrics.growthSeries.currentValues,
      color: "rgb(var(--pal-green-39))",
    },
  ]);
}

function getFixedAssetsChartTheme() {
  return {
    textPrimary: "var(--text-primary)",
    textSecondary: "var(--text-secondary)",
    borderColor: "var(--border-color)",
  };
}

function drawFixedAssetsDoughnutChart(canvasId, labels, data) {
  setTimeout(() => {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const chartTheme = getFixedAssetsChartTheme();
    const existing = Chart.getChart(canvas);
    if (existing) existing.destroy();

    new Chart(canvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data,
            backgroundColor: [
              "rgb(var(--pal-blue-53))",
              "rgb(var(--pal-green-39))",
              "rgb(var(--pal-amber-50-b))",
              "rgb(var(--pal-red-60))",
              "rgb(var(--pal-violet-66))",
              "rgb(var(--pal-cyan-43))",
              "rgb(var(--pal-pink-60))",
            ].slice(0, data.length),
            borderWidth: 0,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: "right",
            labels: {
              color: chartTheme.textSecondary,
              boxWidth: 12,
              padding: 12,
            },
          },
        },
      },
    });
  }, 50);
}

function drawFixedAssetsBarChart(canvasId, labels, datasets) {
  setTimeout(() => {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const chartTheme = getFixedAssetsChartTheme();
    const existing = Chart.getChart(canvas);
    if (existing) existing.destroy();

    new Chart(canvas, {
      type: "bar",
      data: {
        labels,
        datasets: datasets.map((dataset) => ({
          label: dataset.label,
          data: dataset.data,
          backgroundColor: themeColorAlpha(dataset.color, 0.8),
          borderColor: dataset.color,
          borderWidth: 1,
          borderRadius: 4,
        })),
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            labels: {
              color: chartTheme.textSecondary,
              boxWidth: 12,
            },
          },
        },
        scales: {
          x: {
            ticks: { color: chartTheme.textSecondary },
            grid: { color: chartTheme.borderColor },
          },
          y: {
            ticks: { color: chartTheme.textSecondary },
            grid: { color: chartTheme.borderColor },
          },
        },
      },
    });
  }, 50);
}

function drawFixedAssetsLineChart(canvasId, labels, datasets) {
  setTimeout(() => {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    const chartTheme = getFixedAssetsChartTheme();
    const existing = Chart.getChart(canvas);
    if (existing) existing.destroy();

    new Chart(canvas, {
      type: "line",
      data: {
        labels,
        datasets: datasets.map((dataset) => ({
          label: dataset.label,
          data: dataset.data,
          borderColor: dataset.color,
          backgroundColor: themeColorAlpha(dataset.color, 0.2),
          borderWidth: 2,
          fill: false,
          tension: 0.25,
          pointRadius: 3,
          pointBackgroundColor: dataset.color,
        })),
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            labels: {
              color: chartTheme.textSecondary,
              boxWidth: 12,
            },
          },
        },
        scales: {
          x: {
            ticks: { color: chartTheme.textSecondary },
            grid: { color: chartTheme.borderColor },
          },
          y: {
            ticks: { color: chartTheme.textSecondary },
            grid: { color: chartTheme.borderColor },
          },
        },
      },
      plugins: window.SharedCrosshairPlugin ? [window.SharedCrosshairPlugin] : [],
    });
  }, 50);
}
