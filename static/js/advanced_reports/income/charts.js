"use strict";

// ── Income Analytics — Chart.js charts (off / yoy / mom) ──

function _incomeThemeColors() {
  const el = document.querySelector(".income-page") || document.documentElement;
  const cs = getComputedStyle(el);
  const v = (n) => cs.getPropertyValue(n).trim();
  return {
    grid: v("--border-color"),
    tick: v("--text-secondary"),
    legend: v("--text-primary"),
    seg: v("--bg-card"),
    seriesA: v("--inc-series-a") || "#5aa2ff",
    seriesB: v("--inc-series-b") || "#ffb86b",
    up: v("--accent-emerald") || "#00d68f",
    down: v("--accent-rose") || "#ff4d6d",
  };
}

function _incomeChartBaseOpts(stacked, horizontal) {
  const ar = _incomeIsAr();
  const tc = _incomeThemeColors();
  const grid = { color: tc.grid };
  const tick = { color: tc.tick, font: { family: "Inter" } };
  return {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: horizontal ? "y" : "x",
    plugins: {
      legend: {
        labels: { color: tc.legend, usePointStyle: true, boxWidth: 8, font: { family: "Inter" } },
        rtl: ar,
      },
      tooltip: {
        rtl: ar,
        callbacks: {
          label: (c) =>
            `${c.dataset.label}: ${_incomeFmt(c.parsed[horizontal ? "x" : "y"] ?? c.parsed)}`,
        },
      },
    },
    scales: {
      x: {
        stacked,
        grid,
        ticks: horizontal ? { ...tick, callback: (v) => _incomeFmt0(v) } : { ...tick },
        reverse: ar && !horizontal,
      },
      y: {
        stacked,
        grid,
        ticks: horizontal ? { ...tick } : { ...tick, callback: (v) => _incomeFmt0(v) },
        position: ar && !horizontal ? "right" : "left",
      },
    },
  };
}

function _incomeActiveSources(D) {
  const S = window._incomeState;
  return (D.sources || []).filter((s) => {
    if (!S.sources.includes(s.id)) return false;
    const g = (D.groups || []).find((x) => x.source === s.id);
    return !!g && (g.counts ? g.counts.some((c) => c > 0) : g.count_a > 0 || g.count_b > 0);
  });
}

function _incomeGroup(D, src) {
  return (
    (D.groups || []).find((x) => x.source === src) || {
      amount_a: 0,
      amount_b: 0,
      count_a: 0,
      count_b: 0,
    }
  );
}

function _incomeDrawCharts(D) {
  const c1 = document.getElementById("incomeC1");
  const c2 = document.getElementById("incomeC2");
  if (!c1 || !c2 || typeof Chart === "undefined") return;
  if (window._incomeState.mode === "multi") _incomeDrawMulti(D, c1, c2);
  else if (window._incomeState.mode === "off") _incomeDrawOff(D, c1, c2);
  else _incomeDrawCompare(D, c1, c2);
}

function _incomeChartsShell() {
  const S = window._incomeState;
  if (S.mode === "multi") return _incomeChartsShellMulti();
  const titles =
    S.mode === "off"
      ? [t("income_monthly", "Monthly income by source"), t("income_mix", "Income mix")]
      : S.mode === "yoy"
        ? [
            t("income_trend", "Month-by-month trend"),
            t("income_cmp_src", "Period A vs Period B by source"),
          ]
        : [
            t("income_cmp_src", "Period A vs Period B by source"),
            t("income_delta_src", "Change by source"),
          ];
  const cur = wfEsc(window.baseCurrencyCode ? baseCurrencyCode() : "");
  return (
    `<div class="income-charts">` +
    `<div class="income-card"><div class="income-ch-title">${titles[0]}<span>${cur}</span></div><div class="income-ch"><canvas id="incomeC1"></canvas></div></div>` +
    `<div class="income-card"><div class="income-ch-title">${titles[1]}<span>${cur}</span></div><div class="income-ch"><canvas id="incomeC2"></canvas></div></div>` +
    "</div>"
  );
}

function _incomeDrawOff(D, c1, c2) {
  const S = window._incomeState;
  const active = _incomeActiveSources(D).filter((s) => s.id !== "expense"); // outflow: never in income stacks / mix
  const months = S.months.length ? S.months : Array.from({ length: 12 }, (_, i) => i + 1);
  const byMonth = (src, m) => {
    const recs = (D.records || []).filter((r) => r.period === "A" && r.source === src);
    return recs
      .filter((r) => parseInt(r.date.slice(5, 7), 10) === m)
      .reduce((a, r) => a + r.amount, 0);
  };
  window._incomeCharts.push(
    new Chart(c1, {
      type: "bar",
      data: {
        labels: months.map((m) => _incomeMonthName(m, "short")),
        datasets: active
          .map((s) => ({
            label: _incomeSourceLabel(s.id),
            data: months.map((m) => byMonth(s.id, m)),
            backgroundColor: s.color,
            borderRadius: 4,
            maxBarThickness: 38,
          }))
          .concat(_incomeExpenseSets(D, months, [["A", "", "#ef4444"]])),
      },
      options: _incomeChartBaseOpts(true, false),
    })
  );
  const totals = active.map((s) => _incomeGroup(D, s.id).amount_a);
  const sumT = totals.reduce((a, b) => a + b, 0);
  window._incomeCharts.push(
    new Chart(c2, {
      type: "doughnut",
      data: {
        labels: active.map((s) => _incomeSourceLabel(s.id)),
        datasets: [
          {
            data: totals,
            backgroundColor: active.map((s) => s.color),
            borderColor: _incomeThemeColors().seg,
            borderWidth: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "68%",
        plugins: {
          legend: {
            position: "bottom",
            rtl: _incomeIsAr(),
            labels: { color: _incomeThemeColors().legend, usePointStyle: true, boxWidth: 8 },
          },
          tooltip: {
            callbacks: {
              label: (c) =>
                `${c.label}: ${_incomeFmt(c.parsed)} (${sumT ? fmtPct((c.parsed / sumT) * 100, 1) : fmtPct(0, 1)})`,
            },
          },
        },
      },
    })
  );
}

function byMonthSrc(D, period, m) {
  const recs = (D.records || []).filter((r) => r.period === period && r.source !== "expense");
  return recs
    .filter((r) => parseInt(r.date.slice(5, 7), 10) === m)
    .reduce((a, r) => a + r.amount, 0);
}
