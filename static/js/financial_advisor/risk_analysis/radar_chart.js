"use strict";
// Risk radar chart drawing.

window.RA = window.RA || {};

window.RA.drawRiskRadarChart = function (payload) {
  if (typeof _destroyChart === "function") _destroyChart("riskRadarChart");
  const radarData = payload?.radar || {};
  if (!radarData.labels || !radarData.values) return;

  const canvas = document.getElementById("riskRadarChart");
  if (!canvas || !window.Chart) return;
  // On narrow cards long labels are cut off, so they break into one word per line.
  const narrow = canvas.parentElement.clientWidth < 360;
  const buildLabels = () =>
    radarData.labels.map((k) => {
      const text = typeof t === "function" ? t(k, k) : k;
      return narrow ? text.split(" ") : text;
    });
  const labels = buildLabels();

  document.addEventListener("languageChanged", () => {
    if (window._riskRadarChart) {
      window._riskRadarChart.data.labels = buildLabels();
      window._riskRadarChart.update();
    }
  });
  const textPrimary = "var(--text-primary)";
  const gridColor = "var(--border-color)";
  const isRtl = typeof _pageDirection === "function" ? _pageDirection() === "rtl" : false;

  if (window._riskRadarChart) {
    window._riskRadarChart.destroy();
  }

  window._riskRadarChart = new Chart(canvas, {
    type: "radar",
    data: {
      labels: labels,
      datasets: [
        {
          label:
            typeof t === "function" ? t("risk_analysis_risk_score", "Risk Score") : "Risk Score",
          data: radarData.values,
          backgroundColor: "rgb(var(--pal-amber-50), 0.2)",
          borderColor: "rgb(var(--pal-amber-50))",
          pointBackgroundColor: "rgb(var(--pal-amber-50))",
          pointBorderColor: "#fff",
          pointHoverBackgroundColor: "#fff",
          pointHoverBorderColor: "rgb(var(--pal-amber-50))",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      rtl: isRtl,
      scales: {
        r: {
          angleLines: { color: gridColor },
          grid: { color: gridColor },
          pointLabels: {
            color: "rgb(var(--pal-gray-53))",
            font: { size: narrow ? 9 : 11, family: "system-ui, -apple-system, sans-serif" },
          },
          ticks: {
            backdropColor: "transparent",
            color: "var(--text-secondary)",
            stepSize: 20,
            min: 0,
            max: 100,
            display: true,
          },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: "var(--bg-secondary)",
          titleColor: textPrimary,
          bodyColor: textPrimary,
          borderColor: gridColor,
          borderWidth: 1,
          displayColors: false,
          callbacks: {
            label: function (context) {
              return context.formattedValue + " / 100";
            },
          },
        },
      },
    },
  });
};
